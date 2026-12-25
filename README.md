# EB-1A, NIW, EB-1B and O-1 approval rates by quarter

How many petitions USCIS approved and denied, every quarter, as CSV files built from USCIS's own workbooks. The newest quarter is July to September 2026, which USCIS published on 16 December 2026.

![Share of decided petitions approved, by quarter](approval-rates.svg)

| Decided | EB-1A | NIW | EB-1B | O visas |
|---|--:|--:|--:|--:|
| July to September 2026 | 27.7% | 44.0% | 94.0% | 90.0% |
| April to June 2026 | 32.3% | 55.2% | 93.0% | 91.0% |
| January to March 2026 | 41.9% | 48.0% | 93.7% | 91.2% |
| October to December 2025 | 47.5% | 42.4% | 94.9% | 91.0% |
| July to September 2025 | 53.4% | 35.7% | 97.5% | 92.7% |
| April to June 2025 | 66.5% | 54.0% | 97.2% | 93.8% |
| January to March 2025 | 72.7% | 67.3% | 97.8% | 94.6% |
| October to December 2024 | 74.7% | 62.7% | 98.6% | 94.4% |
| July to September 2024 | 74.4% | 61.2% | 98.9% |  |
| April to June 2024 | 70.0% | 68.2% | 97.9% |  |
| January to March 2024 | 71.1% | 75.8% | 97.6% |  |
| October to December 2023 | 73.3% | 76.7% | 97.6% |  |

The rate is petitions approved out of petitions approved or denied in the quarter, whenever they were filed. USCIS publishes the counts and no rate for the green card petitions.

## Short answers

**What is the EB-1A approval rate in 2026?** 27.7% from July to September 2026: 1,217 approved and 3,183 denied. Over fiscal year 2026 (October 2025 to September 2026) it was 37.4%, against 66.9% the year before.

**What is the NIW approval rate in 2026?** 44.0% from July to September 2026: 3,714 approved and 4,727 denied. Over fiscal year 2026 it was 47.4%, against 55.2% the year before.

**What is the O-1A approval rate?** USCIS does not publish one. Its file has a single sheet for all O petitions: O-1A, O-1B in the arts, support staff and extensions. That sheet gives 90.0% from July to September 2026. It is often quoted as the O-1A rate, and it is not.

**Do these rates include appeals?** No. They count USCIS's first decisions.

**Do they say what my chances are?** No. The files do not say who applied, in what field, or what was in the petition.

## Requests for evidence

For work visas USCIS also counts how many petitions were first asked for more evidence. July to September 2026:

| Petition | Decided | Approved | Asked for evidence | Approved after that |
|---|--:|--:|--:|--:|
| H-1B | 128,519 | 97.1% | 10.9% | 84.2% |
| L-1A | 8,422 | 93.2% | 21.5% | 72.9% |
| L-1B | 4,250 | 92.7% | 27.0% | 75.2% |
| O | 9,334 | 90.0% | 25.0% | 65.8% |
| P | 2,926 | 90.6% | 20.4% | 58.5% |
| R-1 | 3,030 | 95.9% | 15.8% | 82.9% |
| TN | 4,447 | 92.4% | 15.7% | 60.7% |

The files on EB-1A, EB-1B and NIW petitions hold no such count.

## Files

| File | Rows | What it holds |
|---|--:|---|
| [data/i140_by_quarter.csv](data/i140_by_quarter.csv) | 96 | Eight green card categories (EB-1A, EB-1B, EB-1C, EB-2, NIW, EB-3), by quarter since October 2023 |
| [data/i129_by_quarter.csv](data/i129_by_quarter.csv) | 56 | H-1B, L-1A, L-1B, O, P, R-1 and TN, by quarter since October 2024, with requests for evidence |
| [data/i129_by_month.csv](data/i129_by_month.csv) | 168 | The same, by month |

A fiscal year starts in October of the year before it. Fiscal year 2026, quarter 4, is July to September 2026. `rfe` means request for evidence.

## Rebuild it

```
python3 build.py
```

The five workbooks from uscis.gov are in [sources](sources), unchanged. The script reads them, writes the CSV files and draws the chart. It needs Python 3.9 and no packages. For every year it checks that the quarters or months add up to the total USCIS prints, and stops if they do not. USCIS revises earlier quarters when it publishes a new file, so small differences from older articles are normal.

## Sources

- USCIS, Form I-140 by Fiscal Year, Quarter, and Case Status: [2026](https://www.uscis.gov/sites/default/files/document/data/i140_fy2026_q4_v1.xlsx), [2025](https://www.uscis.gov/sites/default/files/document/data/i140_fy2025_q4_v1.xlsx), [2024](https://www.uscis.gov/sites/default/files/document/data/i140_fy2024_q4.xlsx)
- USCIS, Nonimmigrant Worker Petitions by Case Status and Request for Evidence: [2026](https://www.uscis.gov/sites/default/files/document/data/i129_quarterly_request_for_evidence_fy2026_q4_v1.xlsx), [2025](https://www.uscis.gov/sites/default/files/document/data/i129_quarterly_request_for_evidence_fy2025_q4_v1.xlsx)
- [USCIS data library](https://www.uscis.gov/tools/reports-and-studies/immigration-and-citizenship-data), where new quarters appear

## Related

- [The same figures with the queue and the country counts](https://frontierresearch.co/eb1a-niw-citations/approval-rate), on Frontier
- [How the 2026 appeals ended](https://frontierresearch.co/eb1a-niw-citations/appeal-success-rate), counted from every decision of the appeals office
- [Petition letter templates and the 2026 appeal decisions as data](https://github.com/founden-bot/eb1a-niw-petition-template)

## Cite as

Frontier (2026). USCIS approval rates by quarter: EB-1A, EB-2 NIW, EB-1B and O visas, with H-1B and L-1 requests for evidence (October 2023 to September 2026). Zenodo. https://doi.org/10.5281/zenodo.25618157

Kept by [Frontier](https://frontierresearch.co), which reads citation records for researchers. Not affiliated with USCIS, and not legal advice. The counts are public data of the US government. Our files and the script are free to use under CC0. Found a wrong number? Open an issue.
