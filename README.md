# DA01 · E-Commerce Sales Analytics

This portfolio project analyzes revenue, gross profit, customer purchase frequency, product performance, and regional sales for a simulated online retailer. It uses **SQLite** for analysis, **Python and Matplotlib** for validation and reporting, and **Power BI** for an optional interactive report built from the included queries and measures.

The included dataset covers January 2024 through December 2025, with 8,068 order lines across 5,493 orders. All results describe the synthetic store and use USD.

![DA01 dashboard showing monthly sales, top products, regional margins, and customer revenue](DA01/output/dashboard.png)

## Workflow

1. Load and validate the order lines in `data/sales.csv`.
2. Calculate line-level revenue and gross profit in SQLite and aggregate the results with six SQL queries.
3. Reconcile the SQL totals in Python and export the result tables and dashboard.
4. Explore the results in the browser preview or assemble the Power BI report.

[Download the interactive HTML preview](DA01-Interactive-Preview.html) and open it in your browser. The preview includes year, region, and category filters.

## Findings

| Question | Result |
|---|---|
| How did sales change? | Net revenue rose 2.8% year over year, from $315,248.65 in 2024 to $324,097.70 in 2025. Across both years the store earned $203,227.25 in gross profit on $639,346.35 of net revenue, a 31.79% margin. |
| Which products drive value? | Ergonomic Chair led net revenue at $182,309.20 with a 12.03% margin. Daypack led gross profit at $28,421.00 on $51,857.00 of revenue, with a 54.81% margin. |
| Where are margins weakest? | West generated $166,293.15 in revenue at 29.21% gross margin. Its Electronics lines averaged a 19.52% effective discount and earned a 17.54% margin. This comparison mixes products and cannot isolate a discount effect. |
| How much do repeat buyers contribute? | 1,063 of 1,173 customers placed two or more orders (90.62%). They accounted for $626,535.10, or 98.00% of net revenue across the full dataset. The rate depends on the observation window and the generator's customer sampling. |

A next analysis for a retailer would compare discount and gross profit for the same electronics SKU across regions and months, then test changes to promotions while monitoring conversion and gross profit. The included data contains completed sales and therefore has no traffic denominator for conversion.

## Run locally

Open the repository folder in VS Code or a terminal. Use Python 3.10 or later.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analyze.py
```

**macOS or Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python analyze.py
```

Open [the dashboard](DA01/output/dashboard.png) and [the KPI export](output/kpis.csv) after the run. The terminal should report that the SQL totals reconciled against the source data. The included CSV is ready to use. Run `python generate.py` to recreate the seeded dataset. That command overwrites `data/sales.csv`. The analysis executes the SQLite schema and named queries, reconciles totals independently in Python, and writes the dashboard plus six result CSVs to `output/`. See [Power BI setup](powerbi/README.md) for the interactive report model and page instructions.

## Data contract

Each row represents one completed order line. Multiple lines can belong to a single order.

| CSV fields | Meaning and format |
|---|---|
| line_id, order_id | Text keys. Line ID uniquely identifies a row. Order ID repeats on multi-line baskets. |
| order_date | ISO date, YYYY-MM-DD. All lines in an order share the date. |
| customer_id, region | Text customer key and sales region. Both are consistent within an order. |
| product_id, product, category | Text product key, display name, and category. Name and category are consistent for each product key. |
| units | Positive whole number of units sold. |
| unit_price_cents, unit_cost_cents | Pre-discount list price and product cost per unit, expressed as integer cents in USD. |
| discount_pct | Whole percentage from 0 to 100. For example, 15 represents 15%. |

**Metrics and scope.** Net revenue is extended list price minus the discount, rounded to the nearest cent per line with half cents rounded up. Gross profit is net revenue minus unit cost times units. Gross margin is total gross profit divided by total net revenue. Average order value is net revenue divided by distinct orders. Repeat customer rate is the share of buyers with two or more distinct orders in the selected window. Effective discount is one minus net revenue divided by extended list price. Returns, taxes, shipping, and operating expenses are outside the demo's scope.

## Use your own dataset

Retain a copy of the demo CSV, map your dataset to the fields above, and replace `data/sales.csv` with the normalized file. Run the analysis and refresh the Power BI query. If the source has actual net sales or profit and lacks list price, cost, or discount, update the SQL view, Python reconciliation and Power Query expressions to use the available source fields before refreshing. If neither profit nor costs are present, publish the revenue analysis and omit gross profit and margin. Confirm how the source handles returns and currencies before comparing totals.

## Project files

| Path | Contents |
|---|---|
| `data/sales.csv` and `generate.py` | Ready-to-use synthetic dataset and reproducible generator |
| `sql/schema.sql` and `sql/analysis.sql` | SQLite schema, reusable metrics view, and six analyses |
| `analyze.py` | CSV loader, SQL runner, independent reconciliation, and dashboard renderer |
| `output/` | Dashboard image and exported SQL results |
| `DA01-Interactive-Preview.html` | Standalone browser preview with year, region, and category filters |
| `powerbi/` | Import query, calendar, measures, report theme, and page build guide |
