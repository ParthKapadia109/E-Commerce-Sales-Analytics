# Build the DA01 Power BI report

The project ships Power Query, DAX, and a theme alongside a rendered Python dashboard. Use Power BI Desktop to assemble and save the interactive report.

1. Extract the project and create a text parameter called `SalesCsvPath` in Power Query. Set it to the absolute path of `data/sales.csv`.
2. Create a blank query named `Sales`. Paste `Sales.pq` into its Advanced Editor, then select **Close & Apply**.
3. Create the calculated table in `Calendar.dax`. Relate Calendar[Date] (one) to Sales[order_date] (many) with single-direction filtering from Calendar. Mark Calendar as the date table using Calendar[Date].
4. Create each measure in `Measures.dax` individually on Sales. Format revenue, profit and average order value as USD. Format margin, discount, repeat rate and YoY as percentages.
5. Import `theme.json` through the report theme menu and build the pages below. Use the actual Month Start date field on time axes. Save as `DA01.pbix`.

| Page | Visuals | Fields and measures |
|---|---|---|
| Executive overview | KPI cards, line chart, regional bars | Net Revenue, Gross Profit, Gross Margin, Orders, Average Order Value, Repeat Customer Rate. Month Start with Net Revenue and Gross Profit. Region with Net Revenue and Gross Profit. |
| Products and regions | Ranked bar chart, scatter plot, matrix | Product by Net Revenue. Scatter with Net Revenue on X, Gross Margin on Y, product in Values (the point identifier), and Units Sold as size. Matrix with Region and Category rows, Net Revenue, Gross Profit, Gross Margin, and Effective Discount Rate values. |
| Customer behavior | Cards, clustered columns, shopper detail table | Customers, Repeat Customers and Repeat Customer Rate. Chart with Repeat Customer Revenue and One-time Customer Revenue. Table with customer_id, Orders, Net Revenue, and Gross Profit. |

Add date and region slicers to all pages. Add Category on the product page. Repeat status uses two or more distinct orders **within the current filter context**, so changing dates or filtering to a product can move a customer between segments. Use a tooltip to explain that behavior. If using a monthly YoY tooltip, format the first year's missing prior-period comparison as blank.

## Validate the import

With filters cleared, confirm $639,346.35 net revenue, $203,227.25 gross profit, 31.79% gross margin, 5,493 orders, 1,173 customers, 1,063 repeat customers, and $116.39 average order value. Compare each page with its corresponding CSV in `output/`. The measures and import script were supplied for assembly in Desktop. The Python and SQLite outputs were executed and reconciled.
