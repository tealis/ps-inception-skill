"""Tests for the inception-phase-package scripts. Run: python3 -m unittest discover -s tests"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "inception-phase-package"
sys.path.insert(0, str(SKILL / "scripts"))

from inception_lib import validate  # noqa: E402

EXAMPLE = json.loads((SKILL / "templates" / "example-inception.json").read_text(encoding="utf-8"))


def codes(report: dict) -> set[str]:
    return {f["code"] for f in report["findings"]}


class ValidateTests(unittest.TestCase):
    def test_example_is_ready_with_warnings(self) -> None:
        report = validate(EXAMPLE)
        self.assertEqual(report["verdict"], "READY_FOR_SIGNOFF")
        self.assertEqual(report["blocker_count"], 0)
        self.assertEqual(report["metrics"]["total_weeks"], 14.0)
        self.assertEqual(report["metrics"]["person_weeks_by_role"]["Full-stack engineer"], 31.0)

    def test_blocked_assumption_blocks(self) -> None:
        data = copy.deepcopy(EXAMPLE)
        data["assumptions"][1]["status"] = "blocked"
        report = validate(data)
        self.assertEqual(report["verdict"], "NOT_READY")
        self.assertIn("ASM_BLOCKED", codes(report))

    def test_uncovered_must_requirement(self) -> None:
        data = copy.deepcopy(EXAMPLE)
        data["delivery_plan"]["phases"][1]["requirement_ids"].remove("FR-03")
        self.assertIn("REQ_UNCOVERED", codes(validate(data)))
        self.assertEqual(validate(data)["verdict"], "NOT_READY")

    def test_unstaffed_phase_and_unknown_phase(self) -> None:
        data = copy.deepcopy(EXAMPLE)
        for member in data["staffing_plan"]:
            member["fte_by_phase"].pop("P3")
        data["staffing_plan"][0]["fte_by_phase"]["P9"] = 1
        found = codes(validate(data))
        self.assertIn("PHASE_UNSTAFFED", found)
        self.assertIn("STAFF_UNKNOWN_PHASE", found)

    def test_signoff_requires_accepting_open_items(self) -> None:
        data = copy.deepcopy(EXAMPLE)
        data["signoff"] = {"signed": True, "name": "A. Client", "role": "Sponsor", "date": "2026-11-12"}
        self.assertIn("SIGNOFF_OPEN_ITEM", codes(validate(data)))
        data["signoff"]["accepted_open_items"] = ["A-02", "A-03"]
        report = validate(data)
        self.assertEqual(report["verdict"], "SIGNED_OFF")

    def test_malformed_input_does_not_raise(self) -> None:
        self.assertEqual(validate([])["verdict"], "NOT_READY")
        self.assertEqual(validate({"requirements": "x", "assumptions": [1]})["verdict"], "NOT_READY")


class ScriptTests(unittest.TestCase):
    def run_script(self, name: str, out_name: str) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.json"
            out = Path(tmp) / out_name
            src.write_text(json.dumps(EXAMPLE), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SKILL / "scripts" / name), "--input", str(src), "--output", str(out)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            return out.read_text(encoding="utf-8")

    def test_check_script_writes_report(self) -> None:
        report = json.loads(self.run_script("check_inception.py", "r.json"))
        self.assertEqual(report["verdict"], "READY_FOR_SIGNOFF")

    def test_render_script_writes_markdown(self) -> None:
        md = self.run_script("render_inception.py", "p.md")
        for heading in ("## 1. Description", "## 3. Requirements", "## 6. Staffing plan (draft)"):
            self.assertIn(heading, md)
        self.assertIn("53.3 person-weeks", md)


if __name__ == "__main__":
    unittest.main()
