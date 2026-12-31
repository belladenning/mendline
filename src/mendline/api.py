"""HTTP bridge between the web interface and Mendline's Python engine."""

import csv
import io
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from mendline.ingestion import load_csv
from mendline.repairs import apply_repairs, propose_repairs
from mendline.reporting import build_report
from mendline.runner import run_detectors

app = FastAPI(title="Mendline", version="0.2.0")
PROJECT_ROOT = Path(__file__).resolve().parents[2]
MAX_UPLOAD_BYTES = 5 * 1024 * 1024
MAX_CELLS = 50_000
MAX_COLUMNS = 100
PREVIEW_ROWS = 20
PREVIEW_FINDINGS = 100


@app.get("/")
def frontend():
    """Serve the web interface from the project folder."""
    return FileResponse(PROJECT_ROOT / "frontend" / "index.html")


@app.get("/sample")
def sample():
    """Return the repository's fictional customer dataset."""
    return FileResponse(
        PROJECT_ROOT / "sample_data" / "demo_customers.csv", media_type="text/csv"
    )


def read_upload(file: UploadFile) -> bytes:
    """Validate the upload before handing it to the existing CSV loader."""
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Please upload a .csv file.")
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Please use a CSV under 5 MB.")
    if b"\0" in data:
        raise HTTPException(400, "CSV cannot contain null bytes.")
    try:
        reader = csv.reader(
            io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True
        )
        headers = next(reader, [])
        if not headers or any(not name.strip() for name in headers):
            raise HTTPException(400, "CSV must have named column headers.")
        if len(set(headers)) != len(headers):
            raise HTTPException(400, "CSV column names must be unique.")
        if len(headers) > MAX_COLUMNS:
            raise HTTPException(413, "Please use at most 100 columns.")
        count = 0
        for row in reader:
            if len(row) != len(headers):
                raise HTTPException(
                    400, "Rows must have the same number of fields as the header."
                )
            count += 1
            if count * len(headers) > MAX_CELLS:
                raise HTTPException(
                    413, "Please use at most 50,000 data cells for this demo."
                )
        if not count:
            raise HTTPException(400, "CSV must contain at least one data row.")
    except (UnicodeDecodeError, csv.Error):
        raise HTTPException(
            400, "Could not read the CSV. Use a UTF-8, comma-separated file."
        ) from None
    return data


def load_upload(file: UploadFile) -> pd.DataFrame:
    """Use the original loader with a temporary file, never the upload's name."""
    data = read_upload(file)
    with TemporaryDirectory() as folder:
        path = Path(folder) / "input.csv"
        path.write_bytes(data)
        try:
            dataframe = load_csv(path)
        except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError):
            raise HTTPException(400, "Could not read the CSV.") from None
    if dataframe.empty:
        raise HTTPException(400, "CSV must contain at least one data row.")
    return dataframe


def json_value(value):
    """Convert missing pandas values to JSON null; preserve all CSV text."""
    if isinstance(value, list):
        return [json_value(item) for item in value]
    return None if pd.isna(value) else str(value)


def summarize(dataframe: pd.DataFrame, findings, repairs) -> dict:
    """Package the existing engine output for rendering, without analyzing in JS."""
    return {
        "report": build_report(findings),
        "row_count": len(dataframe),
        "columns": dataframe.columns.tolist(),
        "rows": [
            [json_value(value) for value in row]
            for row in dataframe.head(PREVIEW_ROWS).itertuples(index=False, name=None)
        ],
        "findings": [
            {
                **asdict(finding),
                "row_index": int(finding.row_index),
                "original_value": json_value(finding.original_value),
            }
            for finding in findings[:PREVIEW_FINDINGS]
        ],
        "repair_count": len(repairs),
        "repairs": [
            {
                **asdict(repair),
                "row_index": int(repair.row_index),
                "original_value": json_value(repair.original_value),
                "repaired_value": json_value(repair.repaired_value),
            }
            for repair in repairs[:PREVIEW_FINDINGS]
        ],
    }


@app.post("/analyze")
def analyze(file: UploadFile = File(...)):
    """Detect, report, and propose repairs; do not modify the input."""
    dataframe = load_upload(file)
    findings = run_detectors(dataframe)
    repairs = propose_repairs(findings)
    return summarize(dataframe, findings, repairs)


@app.post("/clean")
def clean(file: UploadFile = File(...)):
    """Apply only the engine's supported repairs after the user approves."""
    dataframe = load_upload(file)
    findings = run_detectors(dataframe)
    repairs = propose_repairs(findings)
    cleaned = apply_repairs(dataframe, repairs)
    csv_text = cleaned.to_csv(index=False)

    # Analyze the exported representation, including newly empty cells.
    with TemporaryDirectory() as folder:
        path = Path(folder) / "cleaned.csv"
        path.write_text(csv_text, encoding="utf-8", newline="")
        exported = load_csv(path)

    remaining = run_detectors(exported)
    return {
        **summarize(exported, remaining, propose_repairs(remaining)),
        "applied_count": len(repairs),
        "before_report": build_report(findings),
        "cleaned_csv": csv_text,
    }
