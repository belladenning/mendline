"""Integration tests for the actual Python-backed web workflow."""

from pathlib import Path

from fastapi.testclient import TestClient

from mendline.api import app
from mendline.ingestion import load_csv

client = TestClient(app)
DEMO = Path("sample_data/demo_customers.csv")


def upload(endpoint, data, name="data.csv"):
    return client.post(endpoint, files={"file": (name, data, "text/csv")})


def test_frontend_and_sample():
    assert client.get("/").status_code == 200
    assert "Dataset overview" in client.get("/").text
    assert client.get("/sample").content == DEMO.read_bytes()


def test_analyze_returns_real_findings_and_repair_proposals():
    response = upload("/analyze", DEMO.read_bytes())
    assert response.status_code == 200
    result = response.json()
    assert result["report"]["total_findings"] == 5
    assert result["report"]["by_issue_type"] == {
        "outer_whitespace": 2,
        "missing_value": 1,
        "duplicate_row": 2,
    }
    assert result["repair_count"] == 2
    assert result["repairs"][0]["original_value"] == " Ava Smith "
    assert result["repairs"][0]["repaired_value"] == "Ava Smith"


def test_clean_returns_python_export_and_reanalyzes_it(tmp_path):
    original = DEMO.read_bytes()
    response = upload("/clean", original)
    assert response.status_code == 200
    result = response.json()
    assert result["applied_count"] == 2
    assert result["before_report"]["total_findings"] == 5
    assert result["report"]["total_findings"] == 3
    assert result["row_count"] == 4
    path = tmp_path / "cleaned.csv"
    path.write_text(result["cleaned_csv"], encoding="utf-8", newline="")
    frame = load_csv(path)
    assert frame.at[0, "name"] == "Ava Smith"
    assert frame.duplicated().sum() == 1
    assert frame["email"].isna().sum() == 1
    assert DEMO.read_bytes() == original


def test_clean_keeps_leading_zero_identifiers_and_literal_na():
    result = upload("/clean", b"id,name,state\n001, Ava ,NA\n").json()
    assert result["rows"] == [["001", "Ava", "NA"]]
    assert "001,Ava,NA" in result["cleaned_csv"]


def test_whitespace_only_field_is_missing_after_export():
    result = upload("/clean", b'id,name\n001,"   "\n').json()
    assert result["report"]["by_issue_type"] == {"missing_value": 1}
    assert result["rows"] == [["001", None]]


def test_no_repairs_for_review_only_findings():
    result = upload("/clean", b"name,email\nAva,\nAva,\n").json()
    assert result["applied_count"] == 0
    assert result["row_count"] == 2
    assert result["report"]["total_findings"] == 4


def test_invalid_uploads_return_clear_errors():
    invalid = [
        (b"", "empty.csv"),
        (b"only_header\n", "header.csv"),
        (b"name,name\nAva,Noah\n", "duplicate_header.csv"),
        (b"name,email\nAva\n", "ragged.csv"),
        (b"name\n\xff", "invalid_encoding.csv"),
        (b"name\nAva\n", "not_csv.txt"),
        (b"name,email\nAva,Noah\n\n", "blank_row.csv"),
    ]
    for content, name in invalid:
        assert upload("/analyze", content, name).status_code == 400


def test_upload_limits():
    assert upload("/analyze", b"a\n" + b"x" * (5 * 1024 * 1024)).status_code == 413
    assert upload("/analyze", b"a\n" + b"x\n" * 50001).status_code == 413
