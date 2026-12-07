"""Load sales into SQLite, reconcile KPIs and build the portfolio report."""
import csv
from collections import Counter
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter

from generate import FIELDS, INTEGER_FIELDS, ROOT


def load():
    with (ROOT / "data/sales.csv").open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if set(reader.fieldnames or []) != set(FIELDS):
            raise ValueError("Sales CSV must match the schema in README.md")
        rows = [
            {key: int(row[key]) if key in INTEGER_FIELDS else row[key] for key in FIELDS}
            for row in reader
        ]
    if not rows:
        raise ValueError("Sales CSV is empty")
    order_attributes = {}
    product_attributes = {}
    for row in rows:
        for index, key, attributes in (
            (order_attributes, "order_id", ("order_date", "customer_id", "region")),
            (product_attributes, "product_id", ("product", "category")),
        ):
            values = tuple(row[name] for name in attributes)
            if index.setdefault(row[key], values) != values:
                raise ValueError(f"Inconsistent attributes for {row[key]}")
    return rows, order_attributes


def run_queries(rows, out):
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        db.executescript((ROOT / "sql/schema.sql").read_text())
        placeholders = ", ".join(f":{field}" for field in FIELDS)
        db.executemany(f"INSERT INTO sales VALUES ({placeholders})", rows)
        results = {}
        for section in (ROOT / "sql/analysis.sql").read_text().split("-- output: ")[1:]:
            name, query = section.split("\n", 1)
            cursor = db.execute(query)
            results[name] = [dict(row) for row in cursor]
            with (out / f"{name}.csv").open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, [col[0] for col in cursor.description])
                writer.writeheader()
                writer.writerows(results[name])
    return results


def validate(rows, orders, results):
    revenue = sum((r["units"] * r["unit_price_cents"] * (100 - r["discount_pct"]) + 50) // 100
                  for r in rows)
    cost = sum(r["units"] * r["unit_cost_cents"] for r in rows)
    order_counts = Counter(attributes[1] for attributes in orders.values())
    kpi = results["kpis"][0]
    expected = dict(lines=len(rows), orders=len(orders), customers=len(order_counts),
                    revenue_cents=revenue, profit_cents=revenue - cost,
                    repeat_customers=sum(count >= 2 for count in order_counts.values()))
    for key, value in expected.items():
        if kpi[key] != value:
            raise ValueError(f"KPI reconciliation failed for {key}")
    for table in ("monthly", "products", "regions", "customers", "promotion_diagnostics"):
        for key in ("revenue_cents", "profit_cents"):
            if sum(row[key] for row in results[table]) != kpi[key]:
                raise ValueError(f"{table} does not reconcile for {key}")


def render(results, out):
    k = results["kpis"][0]
    money = lambda cents: f"${cents / 100:,.2f}"
    repeat_rate = k["repeat_customers"] / k["customers"]
    monthly = results["monthly"]
    products = results["products"]
    regions = results["regions"]
    customers = results["customers"]
    navy, blue, teal, ink = "#14263B", "#3375CC", "#007D79", "#45596D"

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.labelcolor": ink,
                         "xtick.color": ink, "ytick.color": ink, "text.color": navy})
    fig, grid = plt.subplots(2, 2, figsize=(14, 9.5), facecolor="#F1F5F9")
    fig.subplots_adjust(left=.14, right=.965, bottom=.10, top=.73, hspace=.58, wspace=.53)
    fig.text(.055, .943, "E-commerce sales analytics", fontsize=30, weight="bold")
    fig.text(.056, .901, f"{monthly[0]['month']} to {monthly[-1]['month']}   |   USD   |   DA01",
             color=ink, fontsize=11)
    cards = (
        ("NET REVENUE", money(k["revenue_cents"])), ("GROSS PROFIT", money(k["profit_cents"])),
        ("GROSS MARGIN", f"{k['margin']:.1%}"), ("ORDERS", f"{k['orders']:,}"),
        ("AVERAGE ORDER", money(k["aov_cents"])), ("REPEAT BUYERS", f"{repeat_rate:.1%}"),
    )
    for i, (label, value) in enumerate(cards):
        x = .056 + .151 * i
        fig.text(x, .846, label, fontsize=9, weight="bold", color=ink)
        fig.text(x, .797, value, fontsize=19, weight="bold")

    for ax in grid.flat:
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6)
        ax.set_axisbelow(True)

    ax = grid[0, 0]
    for key, label, color in (("revenue_cents", "Net revenue", blue), ("profit_cents", "Gross profit", teal)):
        ax.plot([row[key] / 100 for row in monthly], color=color, linewidth=2.2, label=label)
    ticks = list(range(0, len(monthly), max(1, len(monthly) // 6)))
    ax.set_xticks(ticks, [monthly[i]["month"] for i in ticks], rotation=20, ha="right")
    dollars = FuncFormatter(lambda value, _: f"${value / 1000:g}k")
    ax.yaxis.set_major_formatter(dollars)
    ax.grid(axis="y", alpha=.2)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_title("Monthly revenue and profit", loc="left", weight="bold", pad=10)

    ax = grid[0, 1]
    ranked = list(reversed(products[:5]))
    ax.barh([r["product"] for r in ranked], [r["revenue_cents"] / 100 for r in ranked], color=blue)
    ax.xaxis.set_major_formatter(dollars)
    ax.grid(axis="x", alpha=.2)
    ax.set_title("Top products by net revenue", loc="left", weight="bold", pad=10)

    ax = grid[1, 0]
    ranked = sorted(regions, key=lambda row: row["margin"])
    bars = ax.barh([r["region"] for r in ranked], [r["margin"] for r in ranked], color=teal)
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.bar_label(bars, labels=[f"{r['margin']:.1%}" for r in ranked], padding=5, color=navy)
    ax.margins(x=.22)
    ax.grid(axis="x", alpha=.2)
    ax.set_title("Gross margin by region", loc="left", weight="bold", pad=10)

    ax = grid[1, 1]
    bars = ax.bar([r["segment"] for r in customers], [r["revenue_cents"] / 100 for r in customers],
                  color=[blue, teal][:len(customers)], width=.5)
    ax.bar_label(bars, labels=[f"{r['customers']:,} buyers" for r in customers], padding=5, color=navy)
    ax.margins(y=.16)
    ax.yaxis.set_major_formatter(dollars)
    ax.grid(axis="y", alpha=.2)
    ax.set_title("Revenue by customer purchase frequency", loc="left", weight="bold", pad=10)

    fig.text(.056, .038, "Portfolio demonstration using synthetic transactions. Gross profit includes product cost.",
             fontsize=10, color=ink)
    fig.savefig(out / "dashboard.png", dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    rows, orders = load()
    results = run_queries(rows, out)
    validate(rows, orders, results)
    render(results, out)
    print("Validated order, customer and financial totals across SQL outputs.")
    print(results["kpis"][0])


if __name__ == "__main__":
    main()
