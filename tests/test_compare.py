import subprocess
import sys
import unittest

from planning_capture import core


class CompareTest(unittest.TestCase):
    def test_unscoped_all_unknown(self):
        r = core.compare()
        self.assertTrue(all(v["verdict"] == "unknown" for v in r["before"]["verdicts"]))

    def test_transitions_separate_from_attainment(self):
        r = core.compare()
        self.assertEqual([t["transition"] for t in r["transitions"]], ["unknown-to-pass"] * 3)
        self.assertEqual(r["target_attainment"], {"passing": 3, "total": 3})
        self.assertIn("coverage", r["transitions_note"])

    def test_no_transition_when_still_unknown(self):
        r = core.compare(core.FIXTURES / "unscoped.json")
        self.assertEqual(r["transitions"], [])
        self.assertEqual(r["target_attainment"]["passing"], 0)

    def test_cli_flag(self):
        out = subprocess.run([sys.executable, "-m", "planning_capture", "--compare"],
                             capture_output=True, text=True, check=True).stdout
        self.assertIn("unknown-to-pass", out)


if __name__ == "__main__":
    unittest.main()
