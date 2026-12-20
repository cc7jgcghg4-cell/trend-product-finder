# Usage Guide (step by step)

This guide shows how to install and run **Trend Product Finder**, what to enter, and what you should see.
No installation needed? Open the **live demo**: <https://cc7jgcghg4-cell-trend-product-finder-app-rgcn5m.streamlit.app/>

---

## Step 1: Install Python

You need **Python 3.10 or newer**. Check in a terminal (Windows: Command Prompt or PowerShell):

```bash
python --version
```

Expected: `Python 3.10.x` or higher. If not, install it from <https://www.python.org/downloads>
(on Windows, tick **"Add python.exe to PATH"** during installation).

## Step 2: Download the project

Either clone it:

```bash
git clone https://github.com/cc7jgcghg4-cell/trend-product-finder.git
cd trend-product-finder
```

or on GitHub click **Code → Download ZIP**, extract it, and open a terminal in the folder that contains `app.py`
(Windows: right-click the empty area of the folder → **Open in Terminal**).

## Step 3: Install the dependencies

```bash
python -m pip install -r requirements.txt
```

Expected: the last line starts with `Successfully installed ...`.
Yellow `WARNING: ... is not on PATH` lines are harmless.

## Step 4: Run the app

```bash
python -m streamlit run app.py
```

Expected: the browser opens <http://localhost:8501> automatically.
If Streamlit asks for an email in the terminal, just press **Enter**.
Keep the terminal open while using the app; press **Ctrl + C** in it to stop the app.

> On macOS/Linux use `python3` instead of `python`.

---

## Step 5: Use the app

### 5.1 Product Ranking

**Input:** nothing, the 20 demo products in `data/demo_products.csv` load automatically.

**Expected result:** the top 3 products, a bar chart and a full table, sorted by the opportunity score.

| Rank | Product | Score |
|---|---|---|
| 1 | Under Desk Treadmill | 81.2 |
| 2 | Dog Paw Cleaner Cup | 80.8 |
| 3 | Portable Neck Fan | 78.8 |

(Values are for the demo data with Google Trends switched off. With live Google Trends the trend values, and so the ranking, change.)

![Product ranking](docs/screenshots/1_ranking.png)

You can filter by category and click **Download ranking as CSV** to save the results (`product_ranking.csv` in your Downloads folder).

### 5.2 Profit Calculator

**Input example:** choose *Under Desk Treadmill* and keep the default values:

| Field | Value |
|---|---|
| Selling price | $249.99 |
| Supplier cost | $95.00 |
| Shipping cost | $25.00 |
| Ad cost per sale | $5.00 |
| Platform / payment fee | 5% |
| Expected sales per month | 100 |

**Expected result:**

| Metric | Value | How it is calculated |
|---|---|---|
| Net profit / sale | **$112.49** | 249.99 − 95 − 25 − 5 − (5% × 249.99) |
| Net margin | **45.0%** | 112.49 / 249.99 |
| Monthly profit | **$11,249.05** | 112.49 × 100 |
| Max ad cost / sale | **$117.49** | 112.49 + 5 (above this, every sale loses money) |

A green "Healthy margin" message appears. If the margin is under 20% the message is yellow; if the product loses money it is red.

![Profit calculator](docs/screenshots/2_profit_calculator.png)

### 5.3 AI Analysis (needs an Anthropic API key)

**Input:** choose a product and click **Analyse with AI**.
The API key is read from the `.env` file (copy `.env.example` to `.env` and paste the key) or from the sidebar field.

**Expected result with a key:** a report with the sections *Verdict, Target Audience, Marketing Ideas, Risks* and *Pricing Tip*, plus a **Download analysis** button (saves a `.md` file).

**Expected result without a key:** a clear message, the rest of the app keeps working:

![AI analysis without a key](docs/screenshots/3_ai_analysis_no_key.png)

### 5.4 Using your own products

In the sidebar choose **Upload my CSV**. The file must have the same columns as `data/demo_products.csv`:

```csv
product_name,category,keyword,supplier_cost,selling_price,shipping_cost,competition,trend_interest
Portable Neck Fan,Gadgets,neck fan,6.50,24.99,3.00,medium,72
```

- `competition` must be `low`, `medium` or `high`
- `trend_interest` is a number from 0 to 100 (used when live Google Trends is off or unavailable)

**Expected result with a wrong file:** the app explains what is wrong instead of crashing:

![Invalid CSV message](docs/screenshots/4_invalid_csv.png)

### 5.5 Live Google Trends (optional)

Tick **Use live Google Trends** in the sidebar. The app downloads the last 3 months of search interest for each keyword.
If Google blocks the request (this happens sometimes), a grey note says so and the CSV values are used instead.

---

## Step 6: Run the tests (optional)

```bash
python -m pytest
```

Expected: `10 passed`.

## Common problems

| Problem | Solution |
|---|---|
| `'pip' is not recognized` | Use `python -m pip install -r requirements.txt` |
| `'streamlit' is not recognized` | Use `python -m streamlit run app.py` |
| `'python' is not recognized` | Reinstall Python and tick **"Add python.exe to PATH"**, or use `py` instead of `python` |
| Blank page for a few seconds | Normal on the first start, wait or press F5 |
