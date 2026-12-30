# Retail Performance Dashboard

A Power BI report over one million rows of public sales data, with the preparation in Python. Read `README.md` for the findings, the data quality table and the structure.

## Commands
| To | Run |
|---|---|
| prepare the data (downloads 45 MB on the first run) | `python prepare_data.py` |
| run the tests | `python -m pytest` |
| open the report | `Retail Performance.pbip`, in Power BI Desktop |

## Rules
- **One definition per number:** every measure lives in the `Key measures` table, with a description. No calculation hidden in a visual.
- **Fair comparison:** 2011 ends on 9 December, so it is compared with 2010 up to the same day.
- **Removed rows are always counted,** with the reason, in `results/data-quality.csv`.
- The report and the model are text files. Close Power BI Desktop before editing them, and open the project afterwards to confirm that it loads.
- After a change, export the finished report to `results/` again, and compare the main totals with the Python calculation.
- Keep the credit to the data source (Online Retail II, CC BY 4.0).

## Documentation
- `README.md` is for visitors: plain language, results first. Update it when behaviour, commands or numbers change.
- `CHANGELOG.md` records what changed for whoever uses the project.
- Working notes stay in `_trabalho/`, which is not versioned.
- This repository is public: no personal data, keys or private notes in files or commit messages.
