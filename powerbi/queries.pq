// One query per block. DataFolder is a text parameter ending with a backslash.

// dim_club
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_club.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source),
    Typed = Table.TransformColumnTypes(Headers, {{"club_id", Int64.Type}, {"club_name", type text}}, "en-US")
in
    Typed

// dim_plan
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_plan.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source),
    Typed = Table.TransformColumnTypes(Headers, {{"plan_id", Int64.Type}, {"plan_name", type text}, {"months", Int64.Type}, {"monthly_fee_azn", Currency.Type}}, "en-US")
in
    Typed

// dim_member
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_member.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source),
    Typed = Table.TransformColumnTypes(Headers, {{"member_id", Int64.Type}, {"club_id", Int64.Type}, {"plan_id", Int64.Type}, {"joined_on", type date}, {"age", Int64.Type}}, "en-US")
in
    Typed

// fact_subscription
let
    Source = Csv.Document(File.Contents(DataFolder & "fact_subscription.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source),
    Typed = Table.TransformColumnTypes(Headers, {{"member_id", Int64.Type}, {"starts_on", type date}, {"ends_on", type date}}, "en-US")
in
    Typed

// fact_visit
let
    Source = Csv.Document(File.Contents(DataFolder & "fact_visit.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source),
    Typed = Table.TransformColumnTypes(Headers, {{"member_id", Int64.Type}, {"visit_date", type date}}, "en-US")
in
    Typed
