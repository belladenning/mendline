from mendline.models import Finding
from mendline.reporting import (
    build_report,
    summarize_findings,
    summarize_findings_by_column,
)


def test_summarize_findings_counts_issue_types():
    findings = [
        Finding(
            row_index=0,
            column_name="name",
            original_value=" Bella ",
            issue_type="outer_whitespace",
            explanation="The value has leading or trailing whitespace.",
        ),
        Finding(
            row_index=1,
            column_name="email",
            original_value=None,
            issue_type="missing_value",
            explanation="The value is missing.",
        ),
        Finding(
            row_index=2,
            column_name="city",
            original_value=" Charlotte ",
            issue_type="outer_whitespace",
            explanation="The value has leading or trailing whitespace.",
        ),
    ]

    summary = summarize_findings(findings)

    # Check the total number of detected issues.
    assert summary["total_findings"] == 3

    # Check that each issue type was counted correctly.
    assert summary["outer_whitespace"] == 2
    assert summary["missing_value"] == 1


def test_summarize_findings_by_column():
    findings = [
        Finding(
            row_index=0,
            column_name="name",
            original_value=" Bella ",
            issue_type="outer_whitespace",
            explanation="The value has leading or trailing whitespace.",
        ),
        Finding(
            row_index=1,
            column_name="email",
            original_value=None,
            issue_type="missing_value",
            explanation="The value is missing.",
        ),
        Finding(
            row_index=2,
            column_name="name",
            original_value=None,
            issue_type="missing_value",
            explanation="The value is missing.",
        ),
        Finding(
            row_index=3,
            column_name=None,
            original_value=["Bella", "bella@example.com"],
            issue_type="duplicate_row",
            explanation="This row is a duplicate of another row in the DataFrame.",
        ),
    ]

    summary = summarize_findings_by_column(findings)

    # Column-level findings should be counted by column.
    assert summary["name"] == 2
    assert summary["email"] == 1

    # Row-level findings should not create a column entry.
    assert None not in summary


def test_build_report_combines_summaries():
    findings = [
        Finding(
            row_index=0,
            column_name="name",
            original_value=" Bella ",
            issue_type="outer_whitespace",
            explanation="The value has leading or trailing whitespace.",
        ),
        Finding(
            row_index=1,
            column_name="email",
            original_value=None,
            issue_type="missing_value",
            explanation="The value is missing.",
        ),
        Finding(
            row_index=2,
            column_name=None,
            original_value=["Bella", "bella@example.com"],
            issue_type="duplicate_row",
            explanation="This row is a duplicate of another row in the DataFrame.",
        ),
    ]

    report = build_report(findings)

    # Check the total number of findings.
    assert report["total_findings"] == 3

    # Check the issue-type summary.
    assert report["by_issue_type"]["outer_whitespace"] == 1
    assert report["by_issue_type"]["missing_value"] == 1
    assert report["by_issue_type"]["duplicate_row"] == 1

    # Row-level issues should not appear in the column summary.
    assert report["by_column"]["name"] == 1
    assert report["by_column"]["email"] == 1
    assert None not in report["by_column"]
