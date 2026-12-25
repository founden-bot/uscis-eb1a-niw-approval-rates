#!/usr/bin/env python3
"""Rebuild the CSV files and the chart from the USCIS workbooks in sources/. Python 3.9 or later, no packages needed.

    python3 build.py

Every fiscal year is checked: the quarters (or months) must add up to the total USCIS prints in the same sheet. If one
does not, the script stops and writes nothing.

To add a quarter: download the new workbooks in a browser from
https://www.uscis.gov/tools/reports-and-studies/immigration-and-citizenship-data, put them in sources/ and change the file
names below. USCIS revises earlier quarters of the same fiscal year, so a new file replaces the year's old one.
"""
import csv
import pathlib
import zipfile
from xml.etree import ElementTree

I140 = {2024: "i140_fy2024_q4.xlsx", 2025: "i140_fy2025_q4_v1.xlsx", 2026: "i140_fy2026_q4_v1.xlsx"}
I129 = {
    2025: "i129_quarterly_request_for_evidence_fy2025_q4_v1.xlsx",
    2026: "i129_quarterly_request_for_evidence_fy2026_q4_v1.xlsx",
}
CATEGORIES = {  # the row label as USCIS prints it, up to its code
    "(E11)": ("EB-1A", "Extraordinary ability"),
    "(E12)": ("EB-1B", "Outstanding professor or researcher"),
    "(E13)": ("EB-1C", "Multinational executive or manager"),
    "(E21)": ("EB-2", "Professional with an advanced degree"),
    "(NIW)": ("NIW", "National interest waiver"),
    "(E31)": ("EB-3 skilled", "Skilled worker"),
    "(E32)": ("EB-3 professional", "Professional with a bachelor's degree"),
    "(EW3)": ("EB-3 other", "Unskilled worker"),
}
CLASSES = {"h1b": "H-1B", "l1a": "L-1A", "l1b": "L-1B", "O": "O", "P": "P", "R1": "R-1", "TN": "TN"}
MONTHS = "October November December January February March April May June July August September".split()
QUARTERS = ["October to December", "January to March", "April to June", "July to September"]
HERE = pathlib.Path(__file__).resolve().parent
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
MAIN = "{%s}" % NS["m"]


def workbook(name):
    z = zipfile.ZipFile(HERE / "sources" / name)
    strings = []
    if "xl/sharedStrings.xml" in z.namelist():
        for item in ElementTree.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            strings.append("".join(t.text or "" for t in item.iter(MAIN + "t")))
    sheets = ElementTree.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS)
    names = [s.get("name") for s in sheets]

    def rows(index):
        for row in ElementTree.fromstring(z.read("xl/worksheets/sheet%d.xml" % (index + 1))).iter(MAIN + "row"):
            cells = []
            for c in row.findall("m:c", NS):
                v = c.find("m:v", NS)
                text = v.text if v is not None else ""
                cells.append((strings[int(text)] if c.get("t") == "s" and text else text or "").strip())
            yield cells

    return names, rows


def number(text):
    return int(float(text)) if text not in ("", "-") else 0


def rate(part, whole):
    return "%.1f" % (100 * part / whole) if whole else ""


def period(fy, q):
    return "%s %d" % (QUARTERS[q - 1], fy - 1 if q == 1 else fy)


def i140():
    out = []
    for fy, name in sorted(I140.items()):
        _, rows = workbook(name)
        found = set()
        for cells in rows(0):
            code = next((c for c in CATEGORIES if cells and cells[0].endswith(c)), None)
            if not code or code in found:
                continue
            found.add(code)
            v = [number(x) for x in cells[1:21]]
            for i, what in enumerate(("received", "approved", "denied")):
                total = sum(v[4 * q + i] for q in range(4))
                assert total == v[16 + i], "%s %s %s: quarters %d, total printed %d" % (name, code, what, total, v[16 + i])
            for q in range(1, 5):
                received, approved, denied, pending = v[4 * (q - 1) : 4 * q]
                out.append([*CATEGORIES[code], fy, q, period(fy, q), received, approved, denied, pending, rate(approved, approved + denied)])
        assert found == set(CATEGORIES), "%s: missing %s" % (name, set(CATEGORIES) - found)
    return out


def i129():
    months, quarters = [], []
    for fy, name in sorted(I129.items()):
        names, rows = workbook(name)
        for suffix, label in CLASSES.items():
            index = next(i for i, n in enumerate(names) if n.endswith("_" + suffix))
            got, total = {}, None
            for cells in rows(index):
                if cells and cells[0] == "TOTAL":
                    total = cells
                elif len(cells) > 10 and cells[1] in MONTHS:
                    got[cells[1]] = cells
            pick = (2, 3, 4, 5, 6, 8, 10)  # received, approved, denied, decided, pending, with a request for evidence, approved after one
            table = [[number(got[m][i]) for i in pick] for m in MONTHS]
            for k in (0, 1, 2, 3, 5, 6):
                assert sum(r[k] for r in table) == number(total[pick[k]]), "%s %s column %d" % (name, label, pick[k])
            for i, r in enumerate(table):
                year = fy - 1 if i < 3 else fy
                months.append([label, fy, "%d-%02d" % (year, (i + 9) % 12 + 1), *r[:3], *r[4:], rate(r[1], r[3]), rate(r[5], r[3]), rate(r[6], r[5])])
            for q in range(4):
                part = table[3 * q : 3 * q + 3]
                s = [sum(r[k] for r in part) for k in range(7)]
                s[4] = part[2][4]
                quarters.append([label, fy, q + 1, period(fy, q + 1), *s[:3], *s[4:], rate(s[1], s[3]), rate(s[5], s[3]), rate(s[6], s[5])])
    return months, quarters


def write(name, header, rows):
    with open(HERE / "data" / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print("%-24s %d rows" % (name, len(rows)))


def chart(green, quarters):
    """approval-rates.svg: four lines, each named at its end."""
    spans = [(fy, q) for fy in sorted(I140) for q in (1, 2, 3, 4)]
    at = {s: i for i, s in enumerate(spans)}
    lines = [
        ("EB-1B", "#00b894", {(r[2], r[3]): float(r[9]) for r in green if r[0] == "EB-1B"}),
        ("O visas", "#f2a600", {(r[1], r[2]): float(r[10]) for r in quarters if r[0] == "O"}),
        ("NIW", "#f47230", {(r[2], r[3]): float(r[9]) for r in green if r[0] == "NIW"}),
        ("EB-1A", "#257de0", {(r[2], r[3]): float(r[9]) for r in green if r[0] == "EB-1A"}),
    ]
    x = lambda s: 50 + at[s] * 560 / (len(spans) - 1)
    y = lambda v: 360 - v * 3.1
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 420" font-family="system-ui, sans-serif" font-size="13" role="img" aria-label="Share of decided petitions approved, by quarter">',
           '<rect width="760" height="420" fill="#ffffff"/>',
           '<text x="50" y="26" font-size="15" font-weight="600" fill="#0b0b0b">Share of decided petitions that USCIS approved, by quarter</text>']
    for v in (0, 25, 50, 75, 100):
        svg.append('<path d="M50 %.1fH610" stroke="#e4e3df"/><text x="42" y="%.1f" text-anchor="end" fill="#52514e">%d%%</text>' % (y(v), y(v) + 4, v))
    for s in spans:
        if s[1] == 1 or s == spans[-1]:
            words = period(*s).split()
            svg.append('<text x="%.1f" y="384" text-anchor="%s" fill="#52514e">%s %s</text>' % (x(s), "start" if s == spans[0] else "end" if s == spans[-1] else "middle", words[0][:3] + " to " + words[2][:3], words[3]))
    for name, color, points in lines:
        own = [(s, points[s]) for s in spans if s in points]
        svg.append('<path d="%s" fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (" ".join("%s%.1f %.1f" % ("L" if i else "M", x(s), y(v)) for i, (s, v) in enumerate(own)), color))
        s, v = own[-1]
        svg.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s" stroke="#ffffff" stroke-width="2"/>' % (x(s), y(v), color))
        svg.append('<text x="%.1f" y="%.1f" fill="#0b0b0b"><tspan font-weight="600">%s</tspan> %.1f%%</text>' % (x(s) + 12, y(v) + (0 if name == "EB-1B" else 9 if name == "O visas" else 4), name, v))
    svg.append('<text x="50" y="408" font-size="12" fill="#52514e">USCIS, Form I-140 and Form I-129 data. O visas: O-1A, O-1B, support staff and extensions together.</text></svg>')
    (HERE / "approval-rates.svg").write_text("\n".join(svg) + "\n")


def main():
    green = i140()
    months, quarters = i129()
    write("i140_by_quarter.csv", ["category", "description", "fiscal_year", "quarter", "period", "received", "approved", "denied", "pending_at_end", "approval_rate"], green)
    tail = ["received", "approved", "denied", "pending_at_end", "decided_after_rfe", "approved_after_rfe", "approval_rate", "rfe_rate", "approval_rate_after_rfe"]
    write("i129_by_quarter.csv", ["class", "fiscal_year", "quarter", "period", *tail], quarters)
    write("i129_by_month.csv", ["class", "fiscal_year", "month", *tail], months)
    chart(green, quarters)


main()
