CREATE TABLE sales (
    line_id TEXT PRIMARY KEY NOT NULL,
    order_id TEXT NOT NULL,
    order_date TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    region TEXT NOT NULL,
    product_id TEXT NOT NULL,
    product TEXT NOT NULL,
    category TEXT NOT NULL,
    units INTEGER NOT NULL CHECK (units > 0),
    unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents > 0),
    unit_cost_cents INTEGER NOT NULL CHECK (unit_cost_cents >= 0),
    discount_pct INTEGER NOT NULL CHECK (discount_pct BETWEEN 0 AND 100)
);

CREATE VIEW sales_metrics AS
SELECT *,
    (units * unit_price_cents * (100 - discount_pct) + 50) / 100 AS revenue_cents,
    units * unit_cost_cents AS cost_cents,
    (units * unit_price_cents * (100 - discount_pct) + 50) / 100
        - units * unit_cost_cents AS profit_cents
FROM sales;
