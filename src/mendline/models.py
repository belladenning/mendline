from dataclasses import dataclass


@dataclass
class Finding:
    """A data-quality issue detected in a CSV."""

    row_index: int
    column_name: str | None
    original_value: object
    issue_type: str
    explanation: str
