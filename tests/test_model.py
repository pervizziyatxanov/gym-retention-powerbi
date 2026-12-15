import base64
import csv
import io
import json
import re
import unittest
import zlib

from build_model import BI, MODEL, ROOT, make_model
from expected_values import benchmarks, load


class Retention(unittest.TestCase):
    def test_snapshot_and_measure_sources(self):
        self.assertEqual(json.loads(MODEL.read_text(encoding="utf-8")), make_model())

    def test_csv_payloads(self):
        for table in make_model()["model"]["tables"]:
            if table["name"] == "Date":
                continue
            query = "\n".join(table["partitions"][0]["source"]["expression"])
            chunks = re.findall(r'"([A-Za-z0-9+/=]{40,})"', query)
            blob = zlib.decompress(base64.b64decode("".join(chunks)), -15)
            header = next(csv.reader(io.StringIO(blob.decode())))
            self.assertEqual(header, [c["name"] for c in table["columns"]])
            self.assertEqual(blob.splitlines(), (ROOT / "data" / (table["name"] + ".csv")).read_bytes().splitlines())

    def test_keys(self):
        members, subs, visits = load()
        self.assertEqual(len(members), 2400)
        self.assertTrue(members.member_id.is_unique)
        self.assertTrue(subs.member_id.isin(members.member_id).all())
        self.assertTrue(visits.member_id.isin(members.member_id).all())
        self.assertTrue(subs.starts_on.le(subs.ends_on).all())

    def test_june_by_club(self):
        months, clubs = benchmarks()
        june = months.loc["2026-06"]
        self.assertEqual(tuple(june[["active", "new", "lapsed", "eligible", "at_risk"]]), (1041, 165, 113, 714, 49))
        self.assertEqual(clubs.at_risk.to_dict(), {"Central": 10, "Harbour": 11, "Hillside": 13, "Station": 15})
        for key in ["active", "new", "lapsed", "eligible", "at_risk", "visits", "monthly_fee_azn"]:
            self.assertEqual(clubs[key].sum(), june[key])

    def test_visual_fields(self):
        fields = set()
        for tab in make_model()["model"]["tables"]:
            for key, kind in (("columns", "Column"), ("measures", "Measure")):
                fields.update((tab["name"], kind, f["name"]) for f in tab.get(key, []))
        pages = BI / "Retention.Report/definition/pages"
        order = json.loads((pages / "pages.json").read_text())["pageOrder"]
        self.assertEqual(len(order), 3)
        for page in order:
            visuals = list((pages / page).glob("visuals/*/visual.json"))
            self.assertEqual(len(visuals), 10)
            for path in visuals:
                visual = json.loads(path.read_text(encoding="utf-8"))["visual"]
                if visual["visualType"] == "textbox":
                    continue
                for role in visual["query"]["queryState"].values():
                    for projection in role["projections"]:
                        (kind, obj), = projection["field"].items()
                        table = obj["Expression"]["SourceRef"]["Entity"]
                        self.assertIn((table, kind, obj["Property"]), fields)
