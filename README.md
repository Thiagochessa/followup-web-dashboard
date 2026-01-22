# Followup Web Dashboard

Web dashboard built with Flask to visualize, filter and export large follow-up datasets originally managed in Excel.

This project replaces heavy Excel workflows (especially large “Sheet1”-style files) with a fast, searchable and exportable web interface.

---

## Features

- Excel to Parquet build pipeline
- Web interface for large datasets
- Global search across all columns
- Filter by specific column
- Sorting by clicking column headers
- Pagination for performance
- Horizontal and vertical scrolling (Excel-like)
- CSV export with fixed, business-friendly column order
- Excel-friendly CSV (semicolon separator + UTF-8 BOM)

---

## Project Structure

Followup_web/
- app.py               Flask web application
- build_followup.py    Builds parquet from Excel source
- requirements.txt     Python dependencies
- .gitignore           Git ignore rules
- README.md

Data files are intentionally not versioned.

---

## Getting Started

1) Create a virtual environment

python -m venv .venv

Activate it on Windows:

.venv\Scripts\activate

---

2) Install dependencies

pip install -r requirements.txt

---

3) Build dataset

Place your Excel file in the project root (not committed) and run:

python build_followup.py

This generates:

followup_FINAL.parquet

---

4) Run the web app

python app.py

Open in your browser:

http://127.0.0.1:5000

---

## CSV Export

The exported CSV:
- preserves column headers
- uses a fixed, business-oriented column order
- opens correctly in Excel (Brazil / EU locale)
- reflects current filters and sorting applied in the UI

---

## Data & Privacy

- No real data is included in this repository
- Generated files (.xlsx, .parquet, .csv) are ignored via .gitignore
- Intended for internal tools or controlled environments

---

## Tech Stack

- Python
- Flask
- Pandas
- PyArrow

---

## Notes

This project was designed to be:
- simple to deploy
- easy to maintain
- familiar for Excel-heavy workflows

---

## License

Internal company use.
