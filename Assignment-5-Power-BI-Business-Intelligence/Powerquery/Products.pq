// Power Query (M) - Products table
let
    Source = Csv.Document(File.Contents("C:\Week5\Products.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),

    RenamedColumns = Table.RenameColumns(PromotedHeaders, {
        {"prod_id", "Product ID"}, {"prod_name", "Product Name"}, {"category", "Category"},
        {"unit_price", "Unit Price"}, {"unit_cost", "Unit Cost"}}),

    // Unit Price is stored as text such as "Rs. 52000" -> remove "Rs." and change to a number
    FixedPrice = Table.TransformColumns(RenamedColumns, {{"Unit Price",
        each Number.From(Text.Trim(Text.Replace(_, "Rs.", ""))), Int64.Type}}),

    ChangedTypes = Table.TransformColumnTypes(FixedPrice, {
        {"Product ID", type text}, {"Product Name", type text}, {"Category", type text}, {"Unit Cost", Int64.Type}})
in
    ChangedTypes
