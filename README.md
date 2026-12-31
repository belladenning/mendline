# Mendline

Mendline is a Python CSV data-quality workbench. It detects common problems, reports where they occur, and applies only repairs that have an unambiguous rule. The original CSV remains unchanged.

![Mendline web interface showing its Python-generated data-quality report](mendline-demo.png)

## Features

- Detects leading and trailing whitespace, missing values, and exact duplicate rows.
- Reports findings by issue type and column with row-level explanations.
- Proposes and applies whitespace repairs to a copy of the data.
- Leaves missing values and duplicates for human review instead of guessing or deleting records.
- Offers a command-line interface and a local web UI backed by the same Python engine.

## Quick start

Python 3.11+ and Git are required to run from a checkout.

```bash
git clone https://github.com/belladenning/mendline.git
cd mendline
python -m venv .venv
```

Activate your virtual environment:

Windows PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install from the project root in editable mode, including optional web and test dependencies:

```bash
python -m pip install -e ".[api,dev]"
```

## Web demo (local)

```bash
python -m uvicorn mendline.api:app --reload
```

Open **http://127.0.0.1:8000** in a browser. The fictional sample loads automatically.

1. Review the five findings and the two proposed whitespace fixes.
2. Click **Apply all 2 whitespace fixes**.
3. The report updates to three findings; remaining missing values and duplicate rows are not changed.
4. Download the cleaned CSV or reset the analysis to the original upload.

You can also upload your own UTF-8 CSV. Stop the local server with Ctrl+C. The browser does not contain a separate cleaning engine: it renders the data returned by Python. The API documentation is available locally at http://127.0.0.1:8000/docs.

## Command-line usage

Analyze:
```bash
python -m mendline sample_data/demo_customers.csv
```

Analyze and save a separate cleaned file:
```bash
python -m mendline sample_data/demo_customers.csv --output cleaned.csv
```

## Example results

| Issue | Before | After |
| --- | ---: | ---: |
| Outer whitespace | 2 | 0 |
| Missing values | 1 | 1 |
| Rows in duplicate groups | 2 | 2 |
| Total findings | 5 | 3 |

A duplicate count includes **every** row in an exact duplicate group, including the first. It does not mean two rows should be deleted.

## Architecture

```text
CLI or browser upload
          |
          v
    CSV ingestion (pandas)
          |
          v
    Detectors -> Finding objects -> Structured report
          |
          v
    Repair proposals -> Apply supported repairs to a copy
          |
          v
    Cleaned CSV
```

The CLI uses the functions in `analyzer.py`. The web API calls the same underlying loading, detection, reporting, and repair functions directly, so it can return data previews as well as reports.

| File | Responsibility |
| --- | --- |
| `ingestion.py` | Load and validate the CSV path; preserve text values |
| `detectors.py` | Identify whitespace, missing values, and exact duplicates |
| `models.py` | Structured Finding objects |
| `runner.py` | Run all detectors |
| `reporting.py` | Aggregate findings |
| `repairs.py` | Propose supported repairs and apply them to a copy |
| `analyzer.py` | Compose the engine for CLI/Python callers |
| `__main__.py` | CLI entry point |
| `api.py` | FastAPI upload, response formatting, and export |
| `frontend/index.html` | HTML/CSS presentation and JavaScript API calls |
| `tests/` | Automated unit and integration tests |

## Testing

```bash
python -m pytest
```

30 tests cover ingestion, detection, repair, reporting, CLI workflow functions, and the web API.

## Design boundaries

- The core reads CSV values as text to preserve identifiers such as `001` and literal values such as `NA`. Empty fields are missing; no schema or type inference is performed.
- Only whitespace is repaired; whitespace-only values can become missing and are reported again after exporting.
- Duplicate detection is exact, not fuzzy. No rows are deleted.
- The output is reserialized CSV, not a byte-identical copy. Spreadsheet software can interpret values as formulas or numbers; use a text editor for untrusted CSVs.
- The local web demo accepts UTF-8 comma-separated files, single unique nonblank headers, up to 5 MB, 100 columns, and 50,000 data cells. It previews 20 rows and up to 100 findings/repairs while reporting totals for the whole file.
- This is a local development demo, not a multi-user production service. No accounts, database, or cloud storage are required. Uploaded bytes are processed in temporary files; the original file is not overwritten.

## Technologies

Python, pandas, dataclasses, argparse, pytest, FastAPI, Uvicorn, HTML, CSS, JavaScript.
