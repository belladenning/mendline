from pathlib import Path

import pandas as pd


def load_csv(file_path: str | Path) -> pd.DataFrame:
    """Validate a file path and load a CSV into a DataFrame."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    if not path.is_file():
        raise ValueError(f"Expected a file, but received: {path}")

    # Preserve CSV text (for example, leading zeros in customer IDs).
    # Treat empty fields as missing without interpreting literal "NA" as missing.
    return pd.read_csv(
        path, dtype=str, keep_default_na=False, na_values=[""], skip_blank_lines=False
    )
