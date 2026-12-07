"""Generate reproducible synthetic e-commerce order lines."""
import csv
from datetime import date
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parent
REGIONS = ("North", "South", "East", "West")
PRODUCTS = [
    ("P01", "USB-C Hub", "Electronics", 4900, 2650),
    ("P02", "Wireless Mouse", "Electronics", 3200, 1480),
    ("P03", "Mechanical Keyboard", "Electronics", 8900, 5600),
    ("P04", "Noise-Canceling Headphones", "Electronics", 14900, 11500),
    ("P05", "Desk Lamp", "Home Office", 4200, 1760),
    ("P06", "Monitor Stand", "Home Office", 5500, 2550),
    ("P07", "Desk Mat", "Home Office", 2400, 700),
    ("P08", "Ergonomic Chair", "Home Office", 23900, 19300),
    ("P09", "Insulated Bottle", "Lifestyle", 2900, 860),
    ("P10", "Travel Mug", "Lifestyle", 2200, 740),
    ("P11", "Daypack", "Lifestyle", 6500, 2700),
    ("P12", "Packing Cubes", "Lifestyle", 2600, 980),
]
FIELDS = ("line_id", "order_id", "order_date", "customer_id", "region",
          "product_id", "product", "category", "units", "unit_price_cents",
          "unit_cost_cents", "discount_pct")
INTEGER_FIELDS = FIELDS[-4:]


def main():
    rng = Random(7101)
    customers = {
        f"C{i:04}": rng.choices(REGIONS, (30, 18, 24, 28))[0]
        for i in range(1, 1201)
    }
    active = list(customers)
    weights = [3 if i < 180 else 1 for i in range(len(active))]
    order_id = line_id = 0
    with (ROOT / "data/sales.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        for year in (2024, 2025):
            for month in range(1, 13):
                monthly_orders = 185 + 20 * (year - 2024) + rng.randrange(35)
                if month >= 11:
                    monthly_orders += 120
                for _ in range(monthly_orders):
                    order_id += 1
                    order_date = date(year, month, rng.randint(1, 28)).isoformat()
                    customer = rng.choices(active, weights)[0]
                    region = customers[customer]
                    for _ in range(rng.choices((1, 2, 3), (60, 33, 7))[0]):
                        line_id += 1
                        product = rng.choice(PRODUCTS)
                        product_id, name, category, price, cost = product
                        discount = rng.choice((0, 0, 5, 10, 15, 20))
                        if region == "West" and category == "Electronics":
                            discount = rng.choice((10, 15, 20, 25, 30))
                        writer.writerow((f"L{line_id:06}", f"O{order_id:05}", order_date,
                                         customer, region, product_id, name, category,
                                         rng.choices((1, 2, 3), (76, 20, 4))[0],
                                         price, cost, discount))


if __name__ == "__main__":
    main()
