-- output: kpis
WITH customer_orders AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS orders
    FROM sales_metrics GROUP BY customer_id
)
SELECT COUNT(*) AS lines,
       COUNT(DISTINCT order_id) AS orders,
       COUNT(DISTINCT customer_id) AS customers,
       SUM(revenue_cents) AS revenue_cents, SUM(profit_cents) AS profit_cents,
       1.0 * SUM(profit_cents) / NULLIF(SUM(revenue_cents), 0) AS margin,
       1.0 * SUM(revenue_cents) / NULLIF(COUNT(DISTINCT order_id), 0) AS aov_cents,
       (SELECT COUNT(*) FROM customer_orders WHERE orders >= 2) AS repeat_customers
FROM sales_metrics;

-- output: monthly
WITH monthly AS (
    SELECT substr(order_date, 1, 7) AS month, SUM(revenue_cents) AS revenue_cents,
           SUM(profit_cents) AS profit_cents, COUNT(DISTINCT order_id) AS orders
    FROM sales_metrics GROUP BY month
)
SELECT current.*, 1.0 * current.revenue_cents / NULLIF(prior.revenue_cents, 0) - 1 AS yoy_growth
FROM monthly current LEFT JOIN monthly prior
ON prior.month = strftime('%Y-%m', current.month || '-01', '-1 year')
ORDER BY current.month;

-- output: products
SELECT product_id, product, category, SUM(units) AS units,
       SUM(revenue_cents) AS revenue_cents, SUM(profit_cents) AS profit_cents,
       1.0 * SUM(profit_cents) / NULLIF(SUM(revenue_cents), 0) AS margin
FROM sales_metrics GROUP BY product_id, product, category
ORDER BY revenue_cents DESC, product_id;

-- output: regions
SELECT region, COUNT(DISTINCT order_id) AS orders,
       COUNT(DISTINCT customer_id) AS customers,
       SUM(revenue_cents) AS revenue_cents, SUM(profit_cents) AS profit_cents,
       1.0 * SUM(profit_cents) / NULLIF(SUM(revenue_cents), 0) AS margin
FROM sales_metrics GROUP BY region ORDER BY revenue_cents DESC, region;

-- output: customers
WITH activity AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS orders,
           SUM(revenue_cents) AS revenue_cents, SUM(profit_cents) AS profit_cents
    FROM sales_metrics GROUP BY customer_id
)
SELECT CASE WHEN orders = 1 THEN 'One-time' ELSE 'Repeat' END AS segment,
       COUNT(*) AS customers, SUM(orders) AS orders,
       SUM(revenue_cents) AS revenue_cents, SUM(profit_cents) AS profit_cents,
       1.0 * SUM(revenue_cents) / COUNT(*) AS revenue_per_customer_cents
FROM activity GROUP BY segment ORDER BY segment;

-- output: promotion_diagnostics
SELECT region, category, COUNT(*) AS lines,
       1.0 - 100.0 * SUM(revenue_cents) / SUM(units * unit_price_cents * 100) AS discount_rate,
       SUM(revenue_cents) AS revenue_cents, SUM(profit_cents) AS profit_cents,
       1.0 * SUM(profit_cents) / NULLIF(SUM(revenue_cents), 0) AS margin
FROM sales_metrics GROUP BY region, category ORDER BY category, region;
