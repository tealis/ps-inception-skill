"""Render an inception.json into a client-readable Markdown inception package.

Usage: python3 scripts/render_inception.py --input inception.json --output inception-package.md
The package is rendered verbatim from the JSON, with the check verdict and
effort totals computed deterministically (no LLM arithmetic).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from inception_lib import (
    items,
    mapping,
    metrics,
    phases_of,
    text,
    validate,
)

DEFAULT_OUTPUT_NAME = "inception-package.md"  # output file extension hint for the worker


def cell(value: Any) -> str:
    return text(value if isinstance(value, str) else str(value if value is not None else "")).replace("|", "\\|").replace("\n", " ")


def table(headers: list[str], rows: list[list[Any]]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(cell(c) for c in row) + " |" for row in rows]
    return lines + [""]


def render(data: dict[str, Any]) -> str:
    report = validate(data)
    stats = metrics(data)
    eng = mapping(data.get("engagement"))
    out: list[str] = [f"# Inception package: {cell(eng.get('title')) or 'Untitled engagement'}", ""]
    out += table(
        ["Client", "Version", "Date", "Status"],
        [[eng.get("client"), eng.get("version"), eng.get("date"), report["verdict"]]],
    )

    out += ["## 1. Description", "", text(data.get("description")) or "_Missing_", ""]

    plan = mapping(data.get("plan_summary"))
    out += ["## 2. Implementation plan summary", "", text(plan.get("summary")) or "_Missing_", ""]
    for heading, key in (("Technology stack", "stack"), ("Components", "components")):
        values = [text(v) for v in items(plan.get(key)) if text(v)]
        if values:
            out += [f"**{heading}:** " + ", ".join(values), ""]

    out += ["## 3. Requirements", ""]
    reqs = [r for r in items(data.get("requirements")) if isinstance(r, dict)]
    out += table(["ID", "Priority", "Requirement", "Source"],
                 [[r.get("id"), r.get("priority"), r.get("text"), r.get("source")] for r in reqs])
    counts = stats["requirements"]
    out += [f"Must: {counts['M']} · Should: {counts['S']} · Could: {counts['C']}", ""]

    out += ["## 4. Assumptions and open questions", ""]
    asms = [a for a in items(data.get("assumptions")) if isinstance(a, dict)]
    out += table(["ID", "Category", "Assumption", "Status", "Owner", "Client note"],
                 [[a.get("id"), a.get("category"), a.get("text"), a.get("status"), a.get("owner"),
                   a.get("client_note")] for a in asms])
    st = stats["assumptions"]
    out += [f"Validated: {st['validated']} · Needs clarification: {st['needs-clarification']} · "
            f"Blocked: {st['blocked']}", ""]

    out += ["## 5. Delivery plan (draft)", ""]
    phases = phases_of(data)
    out += table(["Phase", "Weeks", "Milestones", "Exit gate", "Requirements"],
                 [[f"{p.get('id')}: {p.get('name')}", p.get("duration_weeks"),
                   "; ".join(text(m) for m in items(p.get("milestones"))), p.get("gate"),
                   ", ".join(str(r) for r in items(p.get("requirement_ids")))] for p in phases])
    out += [f"Total duration: {stats['total_weeks']} weeks", ""]

    out += ["## 6. Staffing plan (draft)", ""]
    staff = [s for s in items(data.get("staffing_plan")) if isinstance(s, dict)]
    pids = [text(p.get("id")) for p in phases]
    rows = []
    for s in staff:
        fte = mapping(s.get("fte_by_phase"))
        role = text(s.get("role")) or "(unnamed role)"
        rows.append([role] + [fte.get(pid, 0) for pid in pids] + [stats["person_weeks_by_role"].get(role, 0)])
    out += table(["Role"] + [f"FTE {pid}" for pid in pids] + ["Person-weeks"], rows)
    out += [f"Total effort: {stats['person_weeks_total']} person-weeks. Effort only; no pricing.", ""]

    out += ["## 7. Agreement status", ""]
    signoff = mapping(data.get("signoff"))
    if signoff.get("signed") is True:
        out += [f"Signed off by {cell(signoff.get('name'))} ({cell(signoff.get('role'))}) on "
                f"{cell(signoff.get('date'))}.", ""]
    else:
        out += ["Not signed off yet.", ""]
    if report["findings"]:
        out += ["### Open findings", ""]
        out += table(["Severity", "Code", "Ref", "Message"],
                     [[f["severity"], f["code"], f["ref"], f["message"]] for f in report["findings"]])
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render inception.json to Markdown.")
    parser.add_argument("--input", required=True, help="Path to inception.json")
    parser.add_argument("--output", default=DEFAULT_OUTPUT_NAME, help="Path of the Markdown package")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"Cannot read input: {type(exc).__name__}", file=sys.stderr)
        return 1
    if not isinstance(data, dict):
        print("Top level of inception.json must be a JSON object.", file=sys.stderr)
        return 1
    Path(args.output).write_text(render(data), encoding="utf-8")
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
