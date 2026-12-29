from pathlib import Path

from mendline.analyzer import (
    analyze_csv,
    analyze_with_report,
    clean_csv,
)


def test_analyze_csv_returns_findings():
    # Point to the real sample CSV file.
    file_path = Path("sample_data/messy_customers.csv")

    # Run the full pipeline:
    # CSV file -> DataFrame -> detectors -> findings.
    findings = analyze_csv(file_path)

    # The sample CSV contains two outer-whitespace issues.
    assert len(findings) == 2


def test_clean_csv_applies_supported_repairs(tmp_path):
    # Create a temporary CSV with outer whitespace.
    csv_path = tmp_path / "customers.csv"
    csv_path.write_text("name\n Bella \nNoah\n")

    cleaned_dataframe = clean_csv(csv_path)

    # The supported whitespace repair should be applied.
    assert cleaned_dataframe.at[0, "name"] == "Bella"

    # Clean values should stay unchanged.
    assert cleaned_dataframe.at[1, "name"] == "Noah"


def test_analyze_with_report_returns_findings_and_report(tmp_path):
    csv_path = tmp_path / "customers.csv"
    csv_path.write_text("name,email\n Bella ,bella@example.com\nNoah,\n")

    result = analyze_with_report(csv_path)

    # The result should include both the raw findings and the report.
    assert "findings" in result
    assert "report" in result

    # One whitespace issue and one missing value should be detected.
    assert result["report"]["total_findings"] == 2
    assert result["report"]["by_issue_type"]["outer_whitespace"] == 1
    assert result["report"]["by_issue_type"]["missing_value"] == 1
