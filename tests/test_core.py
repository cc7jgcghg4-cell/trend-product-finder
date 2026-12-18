"""Tests for the parts of the app that don't need the internet.

Run with:  python -m pytest
"""

import io

import pandas as pd
import pytest

from src.ai_analyzer import AIAnalysisError, analyze_product, build_prompt
from src.data_loader import ProductDataError, load_products
from src.profit import calculate_profit
from src.scoring import score_products
from src.trends import add_trend_data


def test_demo_data_loads():
    df = load_products()
    assert len(df) == 20
    assert set(df["competition"]) <= {"low", "medium", "high"}


def test_missing_column_is_reported():
    csv = io.StringIO("product_name,category\nFan,Gadgets\n")
    with pytest.raises(ProductDataError, match="Missing columns"):
        load_products(csv)


def test_wrong_competition_value_is_reported():
    df = load_products().head(1).copy()
    df.loc[0, "competition"] = "huge"
    csv = io.StringIO(df.to_csv(index=False))
    with pytest.raises(ProductDataError, match="competition"):
        load_products(csv)


def test_offline_trend_uses_csv_values():
    df, message = add_trend_data(load_products(), use_live=False)
    assert (df["trend"] == df["trend_interest"]).all()
    assert "CSV" in message


def test_score_formula():
    df = pd.DataFrame({
        "selling_price": [20.0], "supplier_cost": [5.0], "shipping_cost": [5.0],
        "competition": ["low"], "trend": [80.0],
    })
    # margin = 50% -> 100 points; score = 0.4*80 + 0.35*100 + 0.25*100 = 92
    assert score_products(df).loc[0, "score"] == 92.0


def test_ranking_is_sorted():
    df, _ = add_trend_data(load_products(), use_live=False)
    ranked = score_products(df)
    assert ranked["score"].is_monotonic_decreasing
    assert ranked["rank"].tolist() == list(range(1, len(ranked) + 1))


def test_profit_calculation():
    result = calculate_profit(30, 10, 5, ad_cost_per_sale=5, platform_fee_pct=10, monthly_sales=100)
    # fee = 3, total cost = 10 + 5 + 5 + 3 = 23, profit = 7
    assert result.net_profit == 7
    assert result.monthly_profit == 700
    assert result.break_even_ad_cost == 12


def test_profit_rejects_zero_price():
    with pytest.raises(ValueError):
        calculate_profit(0, 10, 5)


def test_ai_needs_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(AIAnalysisError, match="No API key"):
        analyze_product({}, api_key=None)


def test_prompt_contains_product_data():
    df, _ = add_trend_data(load_products(), use_live=False)
    product = score_products(df).iloc[0].to_dict()
    prompt = build_prompt(product)
    assert product["product_name"] in prompt
    assert "Selling price" in prompt
