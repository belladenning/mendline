import pandas as pd

from mendline.runner import run_detectors


def test_run_detectors_collects_findings():
    # Create a small fake DataFrame for the test.
    dataframe = pd.DataFrame(
        {
            "name": [
                "Ava Smith",
                " Noah Davis",  # whitespace problem
            ],
            "email": [
                "ava@example.com",
                None,  # missing-value problem
            ],
        }
    )

    # Run ALL detectors registered in runner.py.
    all_findings = run_detectors(dataframe)

    # We expect 2 total problems:
    # 1 outer-whitespace problem + 1 missing-value problem.
    assert len(all_findings) == 2

    # Create an empty list where we will store the TYPE
    # of each problem that Mendline found.
    issue_types = []

    # Loop through every Finding object returned by the runner.
    for finding in all_findings:
        # Take that Finding's issue_type and add it to our list.
        issue_types.append(finding.issue_type)

    # Check that BOTH detectors actually produced a Finding.
    assert "outer_whitespace" in issue_types
    assert "missing_value" in issue_types
