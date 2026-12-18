"""Loading and validating the product list (CSV file)."""

from pathlib import Path

import pandas as pd

# The demo file lives next to the project, so the path works on any computer.
DEMO_CSV = Path(__file__).resolve().parent.parent / "data" / "demo_products.csv"

REQUIRED_COLUMNS = [
    "product_name",
    "category",
    "keyword",
    "supplier_cost",
    "selling_price",
    "shipping_cost",
    "competition",
    "trend_interest",
]

NUMERIC_COLUMNS = ["supplier_cost", "selling_price", "shipping_cost", "trend_interest"]
COMPETITION_LEVELS = ["low", "medium", "high"]


class ProductDataError(ValueError):
    """Raised when the uploaded CSV does not have the expected format."""


def load_products(source=DEMO_CSV) -> pd.DataFrame:
    """Read a CSV (file path or uploaded file object) and return a clean DataFrame."""
    try:
        df = pd.read_csv(source)
    except Exception as error:
        raise ProductDataError(f"Could not read the CSV file: {error}") from error

    return validate_products(df)


def validate_products(df: pd.DataFrame) -> pd.DataFrame:
    """Check columns and values, and normalise them. Raises ProductDataError."""
    df = df.copy()
    df.columns = [column.strip().lower() for column in df.columns]

    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ProductDataError(f"Missing columns: {', '.join(missing)}")

    if df.empty:
        raise ProductDataError("The CSV file has no products.")

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")
        if df[column].isna().any():
            raise ProductDataError(f"Column '{column}' must contain only numbers.")

    df["competition"] = df["competition"].astype(str).str.strip().str.lower()
    wrong = sorted(set(df["competition"]) - set(COMPETITION_LEVELS))
    if wrong:
        raise ProductDataError(
            f"Column 'competition' must be low, medium or high (found: {', '.join(wrong)})"
        )

    if (df["selling_price"] <= 0).any():
        raise ProductDataError("Column 'selling_price' must be greater than 0.")

    df["trend_interest"] = df["trend_interest"].clip(0, 100)
    return df.reset_index(drop=True)
