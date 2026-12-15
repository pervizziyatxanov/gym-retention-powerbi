"""Refresh the local Power BI data snapshot without external data sources."""
import base64
import json
import re
import zlib
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parent
BI = ROOT / "powerbi"
MODEL = BI / "Retention.SemanticModel" / "model.bim"
TYPES = {"Int64.Type": "int64", "Currency.Type": "decimal", "type text": "string", "type date": "dateTime"}
FORMAT = {"Lapse Rate": "0.0%", "At Risk Share": "0.0%", "Active vs Previous Month": "0.0%",
          "Visits per Active Member": "0.00", "Monthly Fee Run Rate": '#,0 "AZN"'}


def snapshot(name):
    raw = (ROOT / "data" / f"{name}.csv").read_bytes()
    compressed = zlib.compress(raw, 9)[2:-4]  # Raw DEFLATE, as expected by Power Query
    encoded = base64.b64encode(compressed).decode("ascii")
    strings = [f'"{encoded[i:i + 12000]}"' for i in range(0, len(encoded), 12000)]
    payload = " & ".join(strings)
    return f"Binary.Decompress(Binary.FromText({payload}, BinaryEncoding.Base64), Compression.Deflate)"


def table(name, query, fields):
    columns = []
    for key, kind in fields:
        col = {"name": key, "sourceColumn": key, "dataType": kind, "summarizeBy": "none"}
        if kind == "dateTime":
            col["formatString"] = "yyyy-MM-dd"
        if key.endswith("_id"):
            col["isHidden"] = True
        if (name, key) == ("Date", "Date"):
            col["isKey"] = True
        columns.append(col)
    return {"name": name, "columns": columns, "partitions": [
        {"name": name, "mode": "import", "source": {"type": "m", "expression": query.splitlines()}}
    ]}


def measures():
    blocks = (BI / "measures.dax").read_text(encoding="utf-8").strip().split("\n\n")
    result = []
    for block in blocks:
        header, *lines = block.splitlines()
        key = header.removesuffix(" =")
        result.append({"name": key, "expression": lines, "formatString": FORMAT.get(key, "#,0")})
    return result


def make_model():
    queries = (BI / "queries.pq").read_text(encoding="utf-8").strip().split("\n\n")[1:]
    tables = []
    for block in queries:
        header, query = block.split("\n", 1)
        name = header.removeprefix("// ")
        fields = [(field, TYPES[kind]) for field, kind in re.findall(r'\{"(\w+)", ([^}]+)\}', query)]
        file = f'File.Contents(DataFolder & "{name}.csv")'
        if file not in query or not fields:
            raise ValueError(f"Review Power Query schema for {name}")
        tables.append(table(name, query.replace(file, snapshot(name)), fields))

    calendar = """let
    First = #date(2025, 1, 1),
    Last = #date(2026, 6, 30),
    Days = List.Dates(First, Duration.Days(Last-First)+1, #duration(1,0,0,0)),
    Calendar = Table.FromColumns({Days}, type table [Date=date]),
    WithMonth = Table.AddColumn(Calendar, "Month", each Date.ToText([Date], "yyyy-MM", "en-US"), type text)
in
    WithMonth"""
    dates = table("Date", calendar, [("Date", "dateTime"), ("Month", "string")])
    dates["dataCategory"] = "Time"
    tables.append(dates)
    next(t for t in tables if t["name"] == "fact_subscription")["measures"] = measures()
    links = [
        ("dim_member", "club_id", "dim_club", "club_id"),
        ("dim_member", "plan_id", "dim_plan", "plan_id"),
        ("fact_subscription", "member_id", "dim_member", "member_id"),
        ("fact_visit", "member_id", "dim_member", "member_id"),
        ("fact_visit", "visit_date", "Date", "Date"),
    ]
    relationships = [{"name": str(uuid5(NAMESPACE_URL, "retention/" + "/".join(link))),
                      "fromTable": link[0], "fromColumn": link[1],
                      "toTable": link[2], "toColumn": link[3]} for link in links]
    return {"name": "Retention", "compatibilityLevel": 1600,
            "model": {"culture": "en-US", "sourceQueryCulture": "en-US",
                      "defaultPowerBIDataSourceVersion": "powerBI_V3",
                      "tables": tables, "relationships": relationships,
                      "annotations": [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}]}}


if __name__ == "__main__":
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    MODEL.write_text(json.dumps(make_model(), indent=2) + "\n", encoding="utf-8")
