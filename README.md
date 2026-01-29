# JSON Transaction Analyzer CLI

A small Python command-line tool that analyzes transactions stored in a JSON file,
validates data quality, and generates clean summary outputs in CSV and TXT formats.

This project is designed as a reusable automation tool for basic data cleaning and reporting.

---

## What the tool does

- Reads a JSON file containing a list of transaction records
- Validates each record:
  - required keys: `id`, `amount`, `status`
  - `id` must be integer
  - `amount` must be numeric and >= configured minimum
  - `status` must be a non-empty string
- Splits data into:
  - valid records
  - invalid records (with reason)
- Generates reports:
  - summary CSV (metrics + status counts)
  - invalid records CSV (index + reason + raw record)
  - human-readable TXT report

---

## Input format

The input JSON must be a **list** of objects.

Example `transactions.json`:

```json
[
  {"id": 1, "amount": 120, "status": "paid"},
  {"id": 2, "amount": "x", "status": "paid"},
  {"id": 3, "amount": 50, "status": "failed"}
]
Outputs
After running the tool, it generates an output folder (default: outputs/) with:

outputs/summary.csv
Summary metrics + status counts

outputs/invalid_records.csv
Invalid records with reason and JSON payload

outputs/report.txt
Human-readable report for quick review

Project structure
json-transaction-analyzer-cli/
├── json_analyzer.py
├── transactions.json
├── outputs/                # generated reports (not committed)
│   ├── summary.csv
│   ├── invalid_records.csv
│   └── report.txt
Requirements
Python 3.9+

No external libraries required (standard library only)

How to run
Default
python json_analyzer.py
Custom minimum allowed amount
python json_analyzer.py --min-amount 0
Custom output folder
python json_analyzer.py --outdir outputs
Custom CSV delimiter (useful for Excel)
python json_analyzer.py --delimiter ";"
Show more invalid records in TXT report
python json_analyzer.py --top-invalid 20
