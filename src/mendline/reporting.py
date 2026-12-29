from mendline.models import Finding


def summarize_findings(findings: list[Finding]) -> dict:
    """Count total findings and findings by issue type."""
    summary = {"total_findings": len(findings)}

    for finding in findings:
        issue_type = finding.issue_type

        if issue_type not in summary:
            summary[issue_type] = 0

        summary[issue_type] += 1

    return summary


def summarize_findings_by_column(findings: list[Finding]) -> dict:
    """Count findings associated with each column."""
    summary = {}

    for finding in findings:
        # Row-level issues do not belong to a specific column.
        if finding.column_name is None:
            continue

        column_name = finding.column_name

        if column_name not in summary:
            summary[column_name] = 0

        summary[column_name] += 1

    return summary


def build_report(findings: list[Finding]) -> dict:
    """Combine issue and column summaries into one report."""
    issue_summary = summarize_findings(findings)
    column_summary = summarize_findings_by_column(findings)

    return {
        "total_findings": issue_summary["total_findings"],
        "by_issue_type": {
            key: value
            for key, value in issue_summary.items()
            if key != "total_findings"
        },
        "by_column": column_summary,
    }
