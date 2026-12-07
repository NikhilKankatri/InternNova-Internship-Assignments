// Power Query (M) - Sales table
// Home > Transform Data > Home > New Source > Blank Query > Advanced Editor, paste this code.
// Change the file path in the first step to where you saved Sales.csv.
let
    Source = Csv.Document(File.Contents("C:\Week5\Sales.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),

    // remove unnecessary columns
    RemovedColumns = Table.RemoveColumns(PromotedHeaders, {"Row_No", "Remarks"}),

    // rename columns
    RenamedColumns = Table.RenameColumns(RemovedColumns, {
        {"Order_ID", "Order ID"}, {"order_dt", "Order Date"}, {"cust_id", "Customer ID"},
        {"prod_id", "Product ID"}, {"qty", "Quantity"}, {"disc", "Discount"}, {"pay_mode", "Payment Mode"}}),

    // blank / inconsistent payment modes -> Unknown, trimmed, proper case (UPI kept in capitals)
    CleanedPayment = Table.TransformColumns(RenamedColumns, {{"Payment Mode",
        each if _ = null or Text.Trim(_) = "" then "Unknown"
             else if Text.Upper(Text.Trim(_)) = "UPI" then "UPI"
             else Text.Proper(Text.Trim(_)), type text}}),

    // remove duplicate records
    RemovedDuplicates = Table.Distinct(CleanedPayment),

    // remove rows with a blank Quantity (a sale cannot be calculated without it)
    RemovedBlankQuantity = Table.SelectRows(RemovedDuplicates, each [Quantity] <> null and Text.Trim([Quantity]) <> ""),

    // change data types (dates are written as DD-MM-YYYY, so the English (India/UK) culture is used)
    ChangedTypes = Table.TransformColumnTypes(RemovedBlankQuantity, {
        {"Order ID", type text}, {"Order Date", type date}, {"Customer ID", type text},
        {"Product ID", type text}, {"Quantity", Int64.Type}}, "en-GB"),

    // Discount is stored as text like "10%" -> number 0.10
    FixedDiscount = Table.TransformColumns(ChangedTypes, {{"Discount",
        each Number.From(Text.Replace(Text.Trim(_), "%", "")) / 100, Percentage.Type}})
in
    FixedDiscount
