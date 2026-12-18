"""Live search interest from Google Trends, with a safe fallback to the CSV values.

pytrends is an unofficial Google Trends client. Google sometimes blocks it
("429 Too Many Requests"), so every failure falls back to the `trend_interest`
column already in the CSV and the app keeps working.
"""

import pandas as pd

# Google Trends compares at most 5 keywords per request.
BATCH_SIZE = 5


def fetch_google_trends(keywords: list[str], timeframe: str = "today 3-m") -> dict[str, float]:
    """Return {keyword: average interest 0-100} for the given period.

    Raises an exception if Google Trends cannot be reached.
    """
    from pytrends.request import TrendReq  # imported here so tests don't need the network

    client = TrendReq(hl="en-US", tz=0, timeout=(5, 15), retries=1)
    results = {}

    for start in range(0, len(keywords), BATCH_SIZE):
        batch = keywords[start : start + BATCH_SIZE]
        client.build_payload(batch, timeframe=timeframe)
        data = client.interest_over_time()
        for keyword in batch:
            if not data.empty and keyword in data.columns:
                results[keyword] = float(data[keyword].mean())

    return results


def add_trend_data(df: pd.DataFrame, use_live: bool) -> tuple[pd.DataFrame, str]:
    """Add a `trend` column. Returns the DataFrame and a message about the data source."""
    df = df.copy()
    df["trend"] = df["trend_interest"]

    if not use_live:
        return df, "Using trend values from the CSV file."

    try:
        live = fetch_google_trends(df["keyword"].unique().tolist())
    except Exception as error:  # network error, rate limit, Google changes...
        return df, f"Google Trends unavailable ({type(error).__name__}). Using CSV values instead."

    if not live:
        return df, "Google Trends returned no data. Using CSV values instead."

    # Note: each batch of 5 keywords is scaled 0-100 separately by Google,
    # so live values are a rough signal, not an exact comparison.
    df["trend"] = df["keyword"].map(live).fillna(df["trend_interest"]).round(1)
    return df, f"Live Google Trends data loaded for {len(live)} keywords (last 3 months)."
