import unittest

from planning_capture import core


class CoreTest(unittest.TestCase):
    def test_baseline_counts_and_verdicts(self):
        r = core.baseline()
        self.assertEqual(r["counts"], {"sales_order": 2, "work_order": 2, "release": 2, "line": 1})
        self.assertEqual([v["verdict"] for v in r["verdicts"]], ["pass"] * 3)

    def test_lifecycle_excluded(self):
        self.assertEqual(sum(core.baseline()["counts"].values()), 7)

    def test_rule_failures(self):
        d = core.load(core.FIXTURES / "scoped.json")
        d["records"][2]["sku"] = "Z"
        d["records"][0]["due"] = "2026-12-31"
        v = {x["rule"]: x["verdict"] for x in core.evaluate(d)["verdicts"]}
        self.assertEqual(v, {"released_qualified": "fail", "orders_covered": "pass", "priority_due": "fail"})

    def test_bare_list(self):
        r = core.evaluate(core.load(core.FIXTURES / "scoped.json")["records"])
        self.assertEqual(r["counts"]["line"], 1)


if __name__ == "__main__":
    unittest.main()
