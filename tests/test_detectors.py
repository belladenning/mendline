import pandas as pd

from mendline.detectors import (
    detect_duplicate_rows,
    detect_missing_values,
    detect_outer_whitespace,
)


# This test checks that the whitespace detector
# finds both leading and trailing whitespace.
def test_detect_outer_whitespace():
    dataframe = pd.DataFrame(
        {
            "name": [
                "Ava Smith",
                " Noah Davis",
                "Emma Brown ",
            ]
        }
    )

    # Run the whitespace detector.
    findings = detect_outer_whitespace(dataframe)

    # Two names contain outer whitespace.
    assert len(findings) == 2


# This test checks that clean text is not incorrectly flagged.
def test_returns_no_findings_when_values_are_clean():
    dataframe = pd.DataFrame(
        {
            "name": [
                "Ava Smith",
                "Noah Davis",
                "Emma Brown",
            ]
        }
    )

    findings = detect_outer_whitespace(dataframe)

    # None of the names contain outer whitespace.
    assert len(findings) == 0


# This test checks that the whitespace detector
# safely ignores values that are not strings.
def test_ignores_non_text_values():
    dataframe = pd.DataFrame(
        {
            "customer_id": [1, 2, 3],
            "active": [True, False, True],
        }
    )

    findings = detect_outer_whitespace(dataframe)

    # Numbers and booleans should not create whitespace findings.
    assert len(findings) == 0


# This test checks that a Finding object
# stores the correct details about the problem.
def test_finding_stores_correct_details():
    dataframe = pd.DataFrame(
        {
            "name": [
                " Noah Davis",
            ]
        }
    )

    findings = detect_outer_whitespace(dataframe)

    # Exactly one value contains outer whitespace.
    assert len(findings) == 1

    # findings[0] means:
    # get the first Finding object from the findings list.
    assert findings[0].row_index == 0
    assert findings[0].column_name == "name"
    assert findings[0].original_value == " Noah Davis"
    assert findings[0].issue_type == "outer_whitespace"


# This test checks that the missing-value detector
# finds one missing email and stores the correct details.
def test_detect_missing_values():
    dataframe = pd.DataFrame(
        {
            "name": [
                "Ava Smith",
                "Noah Davis",
            ],
            "email": [
                "ava@example.com",
                None,
            ],
        }
    )

    # Run only the missing-value detector.
    findings = detect_missing_values(dataframe)

    # Only one cell contains a missing value.
    assert len(findings) == 1

    # The missing value is in row 1 of the email column.
    assert findings[0].row_index == 1
    assert findings[0].column_name == "email"
    assert findings[0].issue_type == "missing_value"

    # This test checks that the duplicate-row detector


# finds two rows that contain the exact same data.
def test_detect_duplicate_rows():
    dataframe = pd.DataFrame(
        {
            "name": [
                "Ava Smith",
                "Noah Davis",
                "Ava Smith",
            ],
            "email": [
                "ava@example.com",
                "noah@example.com",
                "ava@example.com",
            ],
        }
    )

    findings = detect_duplicate_rows(dataframe)

    assert len(findings) == 2
