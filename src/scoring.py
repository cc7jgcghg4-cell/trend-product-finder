"""Opportunity score: one number (0-100) that ranks products for dropshipping.

    score = 40% trend + 35% profit margin + 25% low competition

Each part is first turned into a 0-100 value so they can be added together.
"""

import pandas as pd

WEIGHTS = {"trend": 0.40, "margin": 0.35, "competition": 0.25}

# Less competition = easier to sell = more points.
COMPETITION_POINTS = {"low": 100, "medium": 60, "high": 20}

# A margin of 50% or more gets full points.
FULL_POINTS_MARGIN = 50


def margin_percent(selling_price, supplier_cost, shipping_cost):
    """Gross margin in % of the selling price (works on numbers or columns)."""
    return (selling_price - supplier_cost - shipping_cost) / selling_price * 100


def margin_points(margin):
    """Convert a margin % into 0-100 points."""
    return (margin / FULL_POINTS_MARGIN * 100).clip(0, 100)


def score_products(df: pd.DataFrame) -> pd.DataFrame:
    """Add margin and score columns, sorted from best to worst opportunity.

    Expects a `trend` column (see trends.add_trend_data).
    """
    df = df.copy()
    df["margin_pct"] = margin_percent(
        df["selling_price"], df["supplier_cost"], df["shipping_cost"]
    ).round(1)

    trend_part = df["trend"].clip(0, 100)
    margin_part = margin_points(df["margin_pct"])
    competition_part = df["competition"].map(COMPETITION_POINTS)

    df["score"] = (
        WEIGHTS["trend"] * trend_part
        + WEIGHTS["margin"] * margin_part
        + WEIGHTS["competition"] * competition_part
    ).round(1)

    df = df.sort_values("score", ascending=False).reset_index(drop=True)
    df.insert(0, "rank", range(1, len(df) + 1))
    return df
