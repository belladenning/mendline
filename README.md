# Mendline

Mendline is a Python tool for detecting and resolving common data-quality issues in CSV files. It separates issues that can be safely repaired from those that require human review.

## Features

- Detects leading and trailing whitespace, missing values, and duplicate rows.
- Reports findings by issue type and column.
- Proposes and applies whitespace repairs without modifying the original file.
- Exports a cleaned CSV through a command-line interface.

## Project structure

- `ingestion.py` — CSV loading and validation
- `detectors.py` — data-quality detection rules
- `models.py` — structured findings
- `repairs.py` — repair proposals and application
- `reporting.py` — issue and column summaries
- `runner.py` — detector coordination
- `analyzer.py` — end-to-end workflows
- `__main__.py` — command-line interface
- `tests/` — automated unit and integration tests

## Installation

Python 3.11 or later is required (tested with Python 3.14.3).

From the project folder, create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install Mendline and its testing dependencies:

```bash
python -m pip install ".[dev]"
```


## Usage

Analyze a CSV:

```bash
python -m mendline sample_data/demo_customers.csv
```

Analyze and save a cleaned copy:

```bash
python -m mendline sample_data/demo_customers.csv --output cleaned.csv
```

## Example results

| Issue | Before | After |
| --- | ---: | ---: |
| Outer whitespace | 2 | 0 |
| Missing values | 1 | 1 |
| Duplicate rows | 2 | 2 |
| Total findings | 5 | 3 |

Missing values and duplicate rows are intentionally left for review rather than automatically filled or deleted.

## Testing

```bash
python -m pytest
```

21 tests passing, covering ingestion, detection, repair, reporting, and integration.

## Technologies

Python, pandas, dataclasses, argparse, pytest