from pathlib import Path

# Path is a Python tool for working with file locations.
# Example: "sample_data/messy_customers.csv"
import pytest

# pytest is the testing library we use to automatically check our code.
from mendline.ingestion import load_csv

# Import the function we want to test.


# ---------------------------------------------------------
# Test 1
# ---------------------------------------------------------
# This test checks that load_csv() successfully loads a real CSV
# and returns a pandas DataFrame.
def test_load_csv_returns_dataframe():

    # Create a Path object pointing to our sample CSV file.
    file_path = Path("sample_data/messy_customers.csv")

    # Call our function.
    # We expect it to read the CSV and return a DataFrame.
    dataframe = load_csv(file_path)

    # Make sure the DataFrame contains at least one row.
    # If the CSV loaded correctly, this should be true.
    assert len(dataframe) > 0

    # Make sure the DataFrame has a column called "name".
    # This tells us we loaded the correct file structure.
    assert "name" in dataframe.columns


# ---------------------------------------------------------
# Test 2
# ---------------------------------------------------------
# This test checks what happens when the file DOES NOT exist.
# Good software should fail in a clear and predictable way.
def test_load_csv_raises_error_when_file_is_missing():

    # Create a path that we know does not exist.
    missing_file = Path("sample_data/does_not_exist.csv")

    # We EXPECT load_csv() to raise a FileNotFoundError.
    #
    # Read this like English:
    #
    # "Run the code below.
    # If it raises FileNotFoundError,
    # the test passes."
    #
    # If no error happens,
    # pytest will fail this test.
    with pytest.raises(FileNotFoundError):
        # This line should raise the error.
        load_csv(missing_file)


def test_loader_preserves_text_and_only_treats_empty_as_missing(tmp_path):
    import pandas as pd

    path = tmp_path / "identifiers.csv"
    path.write_text("id,state,missing\n001,NA,\n", encoding="utf-8")
    frame = load_csv(path)
    assert frame.at[0, "id"] == "001"
    assert frame.at[0, "state"] == "NA"
    assert pd.isna(frame.at[0, "missing"])
