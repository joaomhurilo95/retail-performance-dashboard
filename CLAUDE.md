# Retail Performance Dashboard

## Goal
Show how one million rows of sales become three pages that a manager can use.

## Know before changing
- `DataFolder`, a parameter of the Power BI model, holds the full path of `output_data/model` on each computer.
- The data preparation writes the model tables to `output_data/model` (not versioned) and the CSV copies to `output_data/`.

## Rules
- **One definition per number:** every measure lives in the `Key measures` table, with a description. No calculation hidden in a visual.
- **Fair comparison:** 2011 ends on 9 December, so it is compared with 2010 up to the same day.
- **Removed rows are always counted,** with the reason, in `output_data/data-quality.csv`.
- The report and the model are text files. Close Power BI Desktop before editing them, and open the project afterwards to confirm that it loads.
- After a change, export the finished report to `output_data/` again, and compare the main totals with the Python calculation.
- Keep the credit to the data source (Online Retail II, CC BY 4.0).
- This repository is public: no personal data, keys or private notes in files or commit messages.

## Commands
| To | Run |
|---|---|
| prepare the data (downloads 45 MB on the first run) | `python app/prepare_data.py` |
| run the tests | `python -m pytest` |
| open the report | `app/Retail Performance.pbip`, in Power BI Desktop |

## Documents
| File | What it has |
|---|---|
| `README.md` | What the project is and has today. Written for visitors: plain language, results first. Update it when behaviour, commands or numbers change |
| `docs/media/` | Images and video of the README |
