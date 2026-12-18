"""Trend Product Finder - Streamlit web app.

Run with:  streamlit run app.py
"""

import streamlit as st
from dotenv import load_dotenv

from src.ai_analyzer import AIAnalysisError, analyze_product
from src.data_loader import ProductDataError, load_products
from src.profit import calculate_profit
from src.scoring import WEIGHTS, score_products
from src.trends import add_trend_data

load_dotenv()  # reads ANTHROPIC_API_KEY from the .env file, if there is one

st.set_page_config(page_title="Trend Product Finder", page_icon="🛒", layout="wide")


@st.cache_data(ttl=3600, show_spinner="Fetching Google Trends data...")
def cached_trend_data(df, use_live):
    """Cache Google Trends results for 1 hour so we don't hit the rate limit."""
    return add_trend_data(df, use_live)


# ---------- Sidebar: inputs ----------
st.sidebar.header("1. Product data")
source = st.sidebar.radio("Data source", ["Demo products", "Upload my CSV"])
uploaded = None
if source == "Upload my CSV":
    uploaded = st.sidebar.file_uploader("CSV file", type="csv")
    st.sidebar.caption("Use the same columns as data/demo_products.csv")

st.sidebar.header("2. Trend source")
use_live = st.sidebar.checkbox(
    "Use live Google Trends", value=False,
    help="Needs internet. If Google blocks the request, the CSV values are used.",
)

st.sidebar.header("3. AI analysis (optional)")
sidebar_key = st.sidebar.text_input(
    "Anthropic API key", type="password",
    help="Leave empty to use ANTHROPIC_API_KEY from your .env file.",
)

# ---------- Load and score the data ----------
st.title("🛒 Trend Product Finder")
st.write("Find promising dropshipping products by combining search trends, profit margin and competition.")

if source == "Upload my CSV" and uploaded is None:
    st.info("Upload a CSV file in the sidebar, or switch to the demo products.")
    st.stop()

try:
    products = load_products(uploaded) if uploaded is not None else load_products()
except ProductDataError as error:
    st.error(f"Invalid CSV: {error}")
    st.stop()

products, trend_message = cached_trend_data(products, use_live)
st.caption(f"ℹ️ {trend_message}")
ranked = score_products(products)

tab_rank, tab_profit, tab_ai = st.tabs(["📈 Product Ranking", "💰 Profit Calculator", "🤖 AI Analysis"])

# ---------- Tab 1: ranking ----------
with tab_rank:
    st.subheader("Best opportunities")
    st.caption(
        f"Score = {WEIGHTS['trend']:.0%} trend + {WEIGHTS['margin']:.0%} margin "
        f"+ {WEIGHTS['competition']:.0%} low competition"
    )

    categories = sorted(ranked["category"].unique())
    chosen = st.multiselect("Filter by category", categories, default=categories)
    view = ranked[ranked["category"].isin(chosen)]

    top = view.head(3)
    for column, (_, row) in zip(st.columns(3), top.iterrows()):
        column.metric(f"#{row['rank']} {row['product_name']}", f"{row['score']} / 100",
                      f"{row['margin_pct']}% margin")

    st.bar_chart(view.head(10), x="product_name", y="score", horizontal=True, sort="-score")

    st.dataframe(
        view[["rank", "product_name", "category", "trend", "margin_pct", "competition",
              "selling_price", "score"]],
        hide_index=True, use_container_width=True,
        column_config={
            "score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%.1f"),
            "trend": st.column_config.NumberColumn("Trend (0-100)", format="%.0f"),
            "margin_pct": st.column_config.NumberColumn("Margin %", format="%.1f%%"),
            "selling_price": st.column_config.NumberColumn("Price", format="$%.2f"),
        },
    )

    st.download_button(
        "⬇️ Download ranking as CSV", view.to_csv(index=False).encode("utf-8"),
        file_name="product_ranking.csv", mime="text/csv",
    )

# ---------- Tab 2: profit calculator ----------
with tab_profit:
    st.subheader("Profit calculator")
    name = st.selectbox("Start from a product", ranked["product_name"], key="profit_product")
    item = ranked[ranked["product_name"] == name].iloc[0]

    left, right = st.columns(2)
    price = left.number_input("Selling price ($)", min_value=0.01, value=float(item["selling_price"]))
    cost = left.number_input("Supplier cost ($)", min_value=0.0, value=float(item["supplier_cost"]))
    shipping = left.number_input("Shipping cost ($)", min_value=0.0, value=float(item["shipping_cost"]))
    ads = right.number_input("Ad cost per sale ($)", min_value=0.0, value=5.0)
    fee = right.number_input("Platform / payment fee (%)", min_value=0.0, max_value=100.0, value=5.0)
    sales = right.number_input("Expected sales per month", min_value=0, value=100, step=10)

    result = calculate_profit(price, cost, shipping, ads, fee, int(sales))

    a, b, c, d = st.columns(4)
    a.metric("Net profit / sale", f"${result.net_profit:.2f}")
    b.metric("Net margin", f"{result.margin_pct}%")
    c.metric("Monthly profit", f"${result.monthly_profit:,.2f}")
    d.metric("Max ad cost / sale", f"${result.break_even_ad_cost:.2f}",
             help="If one sale costs more than this in ads, you lose money.")

    if result.net_profit <= 0:
        st.error("This product loses money with these numbers.")
    elif result.margin_pct < 20:
        st.warning("Low margin: little room for ads, returns or price changes.")
    else:
        st.success("Healthy margin.")

# ---------- Tab 3: AI analysis ----------
with tab_ai:
    st.subheader("AI product analysis (Claude)")
    name = st.selectbox("Product to analyse", ranked["product_name"], key="ai_product")
    product = ranked[ranked["product_name"] == name].iloc[0].to_dict()

    if st.button("Analyse with AI", type="primary"):
        with st.spinner("Claude is analysing the product..."):
            try:
                st.session_state["analysis"] = (name, analyze_product(product, api_key=sidebar_key or None))
            except AIAnalysisError as error:
                st.error(str(error))

    saved = st.session_state.get("analysis")
    if saved and saved[0] == name:
        st.markdown(saved[1])
        st.download_button("⬇️ Download analysis", saved[1], file_name=f"{name}_analysis.md")
