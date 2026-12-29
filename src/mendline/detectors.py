import pandas as pd

from mendline.models import Finding


def detect_outer_whitespace(dataframe: pd.DataFrame) -> list[Finding]:
    """Find text values with leading or trailing whitespace."""
    findings = []

    for row_index, row in dataframe.iterrows():
        for column_name, value in row.items():
            if isinstance(value, str) and value != value.strip():
                findings.append(
                    Finding(
                        row_index=row_index,
                        column_name=column_name,
                        original_value=value,
                        issue_type="outer_whitespace",
                        explanation="The value has leading or trailing whitespace.",
                    )
                )

    return findings


def detect_missing_values(dataframe: pd.DataFrame) -> list[Finding]:
    """Find missing values in the DataFrame."""
    findings = []

    for row_index, row in dataframe.iterrows():
        for column_name, value in row.items():
            if pd.isna(value):
                findings.append(
                    Finding(
                        row_index=row_index,
                        column_name=column_name,
                        original_value=value,
                        issue_type="missing_value",
                        explanation="The value is missing.",
                    )
                )

    return findings


def detect_duplicate_rows(dataframe: pd.DataFrame) -> list[Finding]:
    """Flag all rows that have an exact duplicate."""
    findings = []

    # Flag every row in a duplicate group, including the first one.
    duplicates = dataframe[dataframe.duplicated(keep=False)]

    for row_index, row in duplicates.iterrows():
        findings.append(
            Finding(
                row_index=row_index,
                column_name=None,
                original_value=row.tolist(),
                issue_type="duplicate_row",
                explanation="This row is a duplicate of another row in the DataFrame.",
            )
        )

    return findings
