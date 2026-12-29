from mendline.detectors import (
    detect_duplicate_rows,
    detect_missing_values,
    detect_outer_whitespace,
)


def run_detectors(dataframe):
    """Run all registered detectors and collect their findings."""
    all_findings = []

    detectors = [
        detect_outer_whitespace,
        detect_missing_values,
        detect_duplicate_rows,
    ]

    for detector in detectors:
        findings = detector(dataframe)
        all_findings.extend(findings)

    return all_findings
