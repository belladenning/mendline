import pandas as pd

from mendline.models import Finding
from mendline.repairs import (
    Repair,
    apply_repairs,
    propose_repairs,
    propose_whitespace_repair,
)


def test_repair_stores_correct_details():
    # Create one Repair object.
    repair = Repair(
        row_index=1,
        column_name="name",
        original_value=" Noah Davis",
        repaired_value="Noah Davis",
        repair_type="strip_outer_whitespace",
        explanation="Remove leading or trailing whitespace.",
    )

    # Check that the Repair stored the correct values.
    assert repair.row_index == 1
    assert repair.column_name == "name"
    assert repair.original_value == " Noah Davis"
    assert repair.repaired_value == "Noah Davis"
    assert repair.repair_type == "strip_outer_whitespace"


def test_propose_whitespace_repair():
    # Create a Finding that represents detected outer whitespace.
    finding = Finding(
        row_index=1,
        column_name="name",
        original_value=" Noah Davis ",
        issue_type="outer_whitespace",
        explanation="The value has leading or trailing whitespace.",
    )

    repair = propose_whitespace_repair(finding)

    # Confirm that the whitespace repair was created correctly.
    assert repair.repaired_value == "Noah Davis"
    assert repair.original_value == " Noah Davis "
    assert repair.row_index == 1
    assert repair.column_name == "name"
    assert repair.repair_type == "strip_outer_whitespace"


def test_propose_repairs():
    # Check that a supported Finding produces a repair.
    finding = Finding(
        row_index=0,
        column_name="name",
        original_value=" Bella ",
        issue_type="outer_whitespace",
        explanation="The value has leading or trailing whitespace.",
    )

    repairs = propose_repairs([finding])

    assert len(repairs) == 1
    assert repairs[0].repaired_value == "Bella"
    assert repairs[0].repair_type == "strip_outer_whitespace"


def test_propose_repairs_ignores_unsupported_findings():
    # Missing values are detected, but Mendline does not invent replacements.
    finding = Finding(
        row_index=0,
        column_name="email",
        original_value=None,
        issue_type="missing_value",
        explanation="The value is missing.",
    )

    repairs = propose_repairs([finding])

    assert len(repairs) == 0


def test_propose_repairs_handles_multiple_findings():
    # Mix supported and unsupported findings to test the repair loop.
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

    repairs = propose_repairs(findings)

    # Only the two whitespace findings should produce repairs.
    assert len(repairs) == 2
    assert repairs[0].repaired_value == "Bella"
    assert repairs[1].repaired_value == "Charlotte"


def test_apply_repairs_updates_copy():
    # Start with a DataFrame that contains one value needing repair.
    dataframe = pd.DataFrame(
        {
            "name": [
                " Bella ",
                "Noah",
            ]
        }
    )

    repairs = [
        Repair(
            row_index=0,
            column_name="name",
            original_value=" Bella ",
            repaired_value="Bella",
            repair_type="strip_outer_whitespace",
            explanation="Remove leading or trailing whitespace.",
        )
    ]

    cleaned_dataframe = apply_repairs(dataframe, repairs)

    # The cleaned copy should contain the repaired value.
    assert cleaned_dataframe.at[0, "name"] == "Bella"

    # The original DataFrame should remain unchanged.
    assert dataframe.at[0, "name"] == " Bella "
