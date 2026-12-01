import unittest

from planning_capture import core


def verdicts(data):
    return {v["rule"]: v for v in core.evaluate(data)["verdicts"]}


def base():
    return core.load(core.FIXTURES / "scoped.json")


class GapsTest(unittest.TestCase):
    def test_empty_all_unknown_naming_gaps(self):
        for data in ([], {}, {"records": []}, None, "x"):
            v = verdicts(data)
            self.assertTrue(all(x["verdict"] == "unknown" for x in v.values()), data)
        self.assertEqual(verdicts([])["released_qualified"]["gaps"], ["work_order", "release", "line"])

    def test_missing_type(self):
        d = base()
        d["records"] = [r for r in d["records"] if r["type"] != "line"]
        v = verdicts(d)
        self.assertEqual(v["released_qualified"]["verdict"], "unknown")
        self.assertEqual(v["released_qualified"]["gaps"], ["line"])
        self.assertEqual(v["orders_covered"]["verdict"], "pass")

    def test_malformed_records_ignored(self):
        d = base()
        d["records"] += [1, None, "s", [], {"type": ["sales_order"]}, {"type": {}}]
        self.assertEqual(core.evaluate(d)["counts"]["sales_order"], 2)

    def test_unhashable_fields(self):
        d = base()
        d["records"] += [
            {"type": "release", "sku": ["A"]}, {"type": "work_order", "so_id": ["x"], "sku": {"a": 1}},
            {"type": "line", "id": ["L"], "skus": [["A"]]}, {"type": "line", "id": "L2", "skus": None},
            {"type": "sales_order", "id": {}, "priority": [1], "due": 5},
        ]
        v = verdicts(d)
        self.assertEqual(v["released_qualified"]["verdict"], "fail")
        self.assertEqual(v["orders_covered"]["verdict"], "fail")

    def test_duplicate_work_orders(self):
        d = base()
        d["records"].append(dict(d["records"][2]))
        self.assertEqual(verdicts(d)["released_qualified"]["verdict"], "pass")

    def test_unreleased_sku_and_unqualified_line(self):
        d = base()
        d["records"].append({"type": "work_order", "so_id": "SO1", "sku": "C"})
        self.assertEqual(verdicts(d)["released_qualified"]["verdict"], "fail")
        d["records"].append({"type": "release", "sku": "C"})
        self.assertEqual(verdicts(d)["released_qualified"]["verdict"], "fail")
        d["records"][6]["skus"].append("C")
        self.assertEqual(verdicts(d)["released_qualified"]["verdict"], "pass")

    def test_sku_less_work_order_fails(self):
        d = base()
        d["records"].append({"type": "work_order", "so_id": "SO1"})
        d["records"].append({"type": "release"})
        self.assertEqual(verdicts(d)["released_qualified"]["verdict"], "fail")

    def test_horizon_edge(self):
        d = base()
        d["records"][0]["due"] = "2026-12-31"
        self.assertEqual(verdicts(d)["priority_due"]["verdict"], "fail")
        d["records"][0]["due"] = "2026-12-30"
        self.assertEqual(verdicts(d)["priority_due"]["verdict"], "pass")

    def test_priority_3_ignored(self):
        d = base()
        d["records"][1]["due"] = "2099-01-01"
        self.assertEqual(verdicts(d)["priority_due"]["verdict"], "pass")

    def test_missing_due_unknown(self):
        d = base()
        del d["records"][0]["due"]
        v = verdicts(d)["priority_due"]
        self.assertEqual((v["verdict"], v["gaps"]), ("unknown", ["due"]))

    def test_bad_horizon_unknown(self):
        for h in (None, 20261231, ["x"]):
            d = base()
            d["horizon_end"] = h
            v = verdicts(d)["priority_due"]
            self.assertEqual((v["verdict"], v["gaps"]), ("unknown", ["horizon_end"]))

    def test_wrong_fields(self):
        d = {"records": [{"type": t} for t in core.TYPES]}
        v = verdicts(d)
        self.assertEqual(v["released_qualified"]["verdict"], "fail")
        self.assertEqual(v["orders_covered"]["verdict"], "fail")


if __name__ == "__main__":
    unittest.main()
