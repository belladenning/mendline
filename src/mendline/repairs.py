from dataclasses import dataclass

import pandas as pd

from mendline.models import Finding


@dataclass
class Repair:
    """A proposed change to a detected data-quality issue."""

    row_index: int
    column_name: str
    original_value: object
    repaired_value: object
    repair_type: str
    explanation: str


def propose_whitespace_repair(finding: Finding) -> Repair:
    """Propose removal of leading and trailing whitespace."""
    if finding.issue_type != "outer_whitespace":
        raise ValueError(
            "propose_whitespace_repair only accepts outer_whitespace findings."
        )

    repaired_value = finding.original_value.strip()

    return Repair(
        row_index=finding.row_index,
        column_name=finding.column_name,
        original_value=finding.original_value,
        repaired_value=repaired_value,
        repair_type="strip_outer_whitespace",
        explanation="Remove leading or trailing whitespace.",
    )


def propose_repairs(findings: list[Finding]) -> list[Repair]:
    """Generate repairs only for supported issue types."""
    repairs = []

    for finding in findings:
        if finding.issue_type == "outer_whitespace":
            repairs.append(propose_whitespace_repair(finding))

    return repairs


def apply_repairs(dataframe: pd.DataFrame, repairs: list[Repair]) -> pd.DataFrame:
    """Apply repairs to a copy, leaving the original unchanged."""
    cleaned_dataframe = dataframe.copy()

    for repair in repairs:
        cleaned_dataframe.at[repair.row_index, repair.column_name] = (
            repair.repaired_value
        )

    return cleaned_dataframe
