// Power Query (M) - Customers table
let
    Source = Csv.Document(File.Contents("C:\Week5\Customers.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),

    // remove unnecessary columns (personal contact details are not needed for the analysis)
    RemovedColumns = Table.RemoveColumns(PromotedHeaders, {"email", "phone"}),

    RenamedColumns = Table.RenameColumns(RemovedColumns, {
        {"cust_id", "Customer ID"}, {"cust_name", "Customer Name"}, {"city", "City"},
        {"region", "Region"}, {"segment", "Segment"}}),

    // trim spaces and fix capital letters in names and cities
    CleanedText = Table.TransformColumns(RenamedColumns, {
        {"Customer Name", each Text.Proper(Text.Trim(_)), type text},
        {"City", each Text.Proper(Text.Trim(_)), type text}}),

    // missing segment -> Unknown
    FilledSegment = Table.ReplaceValue(CleanedText, null, "Unknown", Replacer.ReplaceValue, {"Segment"}),

    // remove duplicate customers
    RemovedDuplicates = Table.Distinct(FilledSegment),

    ChangedTypes = Table.TransformColumnTypes(RemovedDuplicates, {
        {"Customer ID", type text}, {"Region", type text}, {"Segment", type text}})
in
    ChangedTypes
