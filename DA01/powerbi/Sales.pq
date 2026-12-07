let
    Source = Csv.Document(File.Contents(SalesCsvPath), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"line_id", type text}, {"order_id", type text}, {"order_date", type date},
        {"customer_id", type text}, {"region", type text}, {"product_id", type text},
        {"product", type text}, {"category", type text}, {"units", Int64.Type},
        {"unit_price_cents", Int64.Type}, {"unit_cost_cents", Int64.Type}, {"discount_pct", Int64.Type}
    }, "en-US"),
    Gross = Table.AddColumn(Typed, "list_value_cents", each [units] * [unit_price_cents], Int64.Type),
    Revenue = Table.AddColumn(Gross, "revenue_cents",
        each Number.IntegerDivide([list_value_cents] * (100 - [discount_pct]) + 50, 100), Int64.Type),
    Profit = Table.AddColumn(Revenue, "profit_cents",
        each [revenue_cents] - [units] * [unit_cost_cents], Int64.Type)
in
    Profit
