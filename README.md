# 🛒 Trend Product Finder

**🔗 Live demo:** <https://cc7jgcghg4-cell-trend-product-finder-app-rgcn5m.streamlit.app/> (opens in any browser, nothing to install)

**📘 Step-by-step usage guide with screenshots:** [USAGE_GUIDE.md](USAGE_GUIDE.md)

A web app that helps **dropshipping sellers find products worth testing**.
It combines three signals into one **opportunity score (0-100)**:

| Signal | Weight | Where it comes from |
|---|---|---|
| Search trend | 40% | Live **Google Trends** (last 3 months), or the value in the CSV |
| Profit margin | 35% | `(selling price - supplier cost - shipping) / selling price` |
| Competition | 25% | `low` = 100 points, `medium` = 60, `high` = 20 |

## Features

1. **📈 Product Ranking:** ranks all products by score, with a chart, a category filter and a CSV download.
2. **💰 Profit Calculator:** net profit per sale, net margin, monthly profit and the maximum ad cost per sale before you lose money.
3. **🤖 AI Analysis:** **Claude** (Anthropic API) writes a verdict, target audience, marketing ideas, risks and a pricing tip for the selected product.

## Installation

**Requirements:** Python **3.10+** and internet access (only for Google Trends and the AI analysis).

```bash
git clone https://github.com/cc7jgcghg4-cell/trend-product-finder.git
cd trend-product-finder

# (recommended) create a virtual environment
python -m venv venv
# Windows:      venv\Scripts\activate
# macOS/Linux:  source venv/bin/activate

pip install -r requirements.txt
```

> If `pip` is not recognised (common on Windows), use `python -m pip install -r requirements.txt`.

### API key (optional, only for the AI Analysis tab)

1. Create a key at <https://platform.claude.com> (Settings → API Keys).
2. Copy `.env.example` to `.env` and paste your key:
   ```
   ANTHROPIC_API_KEY=sk-ant-...
   ```
   Or paste the key into the **sidebar** of the app.

Without a key, everything else works and the AI tab shows a message.

## Execution

```bash
streamlit run app.py
```

The app opens in your browser at <http://localhost:8501>.
If `streamlit` is not recognised, use `python -m streamlit run app.py`.

Run the tests with:

```bash
python -m pytest
```

## Input / Output

### Input: a CSV file

The demo file `data/demo_products.csv` (20 products) is loaded by default.
To use your own products, choose **"Upload my CSV"** in the sidebar. The file needs these columns:

| Column | Type | Example |
|---|---|---|
| `product_name` | text | Portable Neck Fan |
| `category` | text | Gadgets |
| `keyword` | text (Google search term) | neck fan |
| `supplier_cost` | number ($) | 6.50 |
| `selling_price` | number ($, > 0) | 24.99 |
| `shipping_cost` | number ($) | 3.00 |
| `competition` | `low` / `medium` / `high` | medium |
| `trend_interest` | number 0-100 (used when Google Trends is off or unavailable) | 72 |

If a column is missing or a value is wrong, the app shows a clear error message.

### Output

- **On screen:** ranking table, chart, profit metrics and the AI report.
- **Files:** the **"Download ranking as CSV"** button saves `product_ranking.csv` and **"Download analysis"** saves the AI report as a Markdown (`.md`) file. Both go to your browser's Downloads folder.

## Project Structure

```
trend-product-finder/
├── app.py                  # Streamlit user interface (entry point)
├── src/
│   ├── data_loader.py      # Reads and validates the CSV
│   ├── trends.py           # Google Trends + fallback to CSV values
│   ├── scoring.py          # Opportunity score formula
│   ├── profit.py           # Profit calculator
│   └── ai_analyzer.py      # Claude API call and error handling
├── data/demo_products.csv  # Demo data
├── tests/test_core.py      # Unit tests (pytest)
├── docs/                   # Screenshots and the AI conversation log
├── USAGE_GUIDE.md          # Step-by-step guide with expected results
├── requirements.txt
├── .env.example            # Template for the API key
└── AI_COLLABORATION.md     # How GenAI was used in this project
```

## Key Technologies

| Library | Why it is used |
|---|---|
| **Streamlit** | Builds a web interface in pure Python, so no HTML/JavaScript is needed |
| **pandas** | Reading the CSV and calculating scores for all products at once |
| **pytrends** | Unofficial Google Trends client for real search-interest data |
| **anthropic** | Official Python SDK for the Claude API (AI analysis) |
| **python-dotenv** | Loads the API key from `.env`, so the key is never written in the code |
| **pytest** | Automated tests for the data, scoring and profit logic |

## Design Decisions and Limitations

- **Google Trends can block requests** (HTTP 429). The app then uses the `trend_interest` values from the CSV and says so on screen, so it never crashes. Results are cached for 1 hour to send fewer requests.
- Google Trends scales each group of 5 keywords separately, so live trend values are a **rough signal**.
- The score weights are a simple, explainable starting point; they live in `src/scoring.py` and can be changed.
- The AI analysis is advice, not a guarantee. Always test a product with a small budget first.
- The demo prices and trend values are realistic examples, not live market data.
