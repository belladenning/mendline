from pathlib import Path

import pandas as pd

from mendline.ingestion import load_csv
from mendline.models import Finding
from mendline.repairs import apply_repairs, propose_repairs
from mendline.reporting import build_report
from mendline.runner import run_detectors


def analyze_csv(file_path: str | Path) -> list[Finding]:
    """Load a CSV and return all detected findings."""
    dataframe = load_csv(file_path)
    return run_detectors(dataframe)


def clean_csv(file_path: str | Path) -> pd.DataFrame:
    """Apply supported repairs and return a cleaned DataFrame."""
    dataframe = load_csv(file_path)
    findings = run_detectors(dataframe)
    repairs = propose_repairs(findings)
    return apply_repairs(dataframe, repairs)


def analyze_with_report(file_path: str | Path) -> dict:
    """Return individual findings and a structured summary."""
    dataframe = load_csv(file_path)
    findings = run_detectors(dataframe)
    report = build_report(findings)

    return {
        "findings": findings,
        "report": report,
    }
