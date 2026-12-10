"""Shared, stdlib-only helpers for the inception-phase-package skill.

Deterministic checks over an ``inception.json`` document. Pure standard
library; the functions do no file or network access.
"""

from __future__ import annotations

from typing import Any

PRIORITIES = ("M", "S", "C")
STATUSES = ("validated", "needs-clarification", "blocked")
CATEGORIES = ("business", "technical", "data", "integration")
REQUIRED_SECTIONS = (
    "engagement",
    "description",
    "plan_summary",
    "requirements",
    "assumptions",
    "delivery_plan",
    "staffing_plan",
)

BLOCKER = "blocker"
WARNING = "warning"


def text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def items(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def phases_of(data: dict[str, Any]) -> list[dict[str, Any]]:
    return [p for p in items(mapping(data.get("delivery_plan")).get("phases")) if isinstance(p, dict)]


def metrics(data: dict[str, Any]) -> dict[str, Any]:
    """Counts and effort totals. Effort = FTE x phase duration (weeks)."""
    reqs = [r for r in items(data.get("requirements")) if isinstance(r, dict)]
    asms = [a for a in items(data.get("assumptions")) if isinstance(a, dict)]
    phases = phases_of(data)
    durations = {text(p.get("id")): number(p.get("duration_weeks")) or 0.0 for p in phases}
    per_role: dict[str, float] = {}
    for member in items(data.get("staffing_plan")):
        if not isinstance(member, dict):
            continue
        total = 0.0
        for phase_id, fte in mapping(member.get("fte_by_phase")).items():
            total += (number(fte) or 0.0) * durations.get(phase_id, 0.0)
        per_role[text(member.get("role")) or "(unnamed role)"] = round(total, 2)
    return {
        "requirements": {p: sum(1 for r in reqs if r.get("priority") == p) for p in PRIORITIES},
        "assumptions": {s: sum(1 for a in asms if a.get("status") == s) for s in STATUSES},
        "total_weeks": round(sum(durations.values()), 2),
        "person_weeks_total": round(sum(per_role.values()), 2),
        "person_weeks_by_role": per_role,
    }


def validate(data: Any) -> dict[str, Any]:
    """Return {verdict, findings, metrics}. Never raises on malformed input."""
    findings: list[dict[str, str]] = []

    def add(severity: str, code: str, message: str, ref: str = "") -> None:
        findings.append({"severity": severity, "code": code, "message": message, "ref": ref})

    if not isinstance(data, dict):
        add(BLOCKER, "SCHEMA_ROOT", "Top level of inception.json must be a JSON object.")
        return _finish(findings, {}, {})

    for section in REQUIRED_SECTIONS:
        if not data.get(section):
            add(BLOCKER, "SCHEMA_MISSING", f"Section '{section}' is missing or empty.", section)

    # --- requirements -------------------------------------------------------
    req_ids: dict[str, str] = {}
    for req in items(data.get("requirements")):
        if not isinstance(req, dict):
            add(BLOCKER, "REQ_INVALID", "A requirement entry is not an object.")
            continue
        rid = text(req.get("id"))
        if not rid or not text(req.get("text")):
            add(BLOCKER, "REQ_INCOMPLETE", "Requirement needs both 'id' and 'text'.", rid)
        if rid in req_ids:
            add(BLOCKER, "REQ_DUPLICATE_ID", f"Duplicate requirement id '{rid}'.", rid)
        req_ids[rid] = text(req.get("priority"))
        if req.get("priority") not in PRIORITIES:
            add(BLOCKER, "REQ_PRIORITY", f"Priority must be one of {PRIORITIES}.", rid)

    # --- delivery plan ------------------------------------------------------
    covered: set[str] = set()
    phase_ids: set[str] = set()
    for phase in phases_of(data):
        pid = text(phase.get("id"))
        if not pid:
            add(BLOCKER, "PHASE_NO_ID", "Every phase needs an 'id'.")
        if pid in phase_ids:
            add(BLOCKER, "PHASE_DUPLICATE_ID", f"Duplicate phase id '{pid}'.", pid)
        phase_ids.add(pid)
        if (number(phase.get("duration_weeks")) or 0) <= 0:
            add(BLOCKER, "PHASE_DURATION", "duration_weeks must be a positive number.", pid)
        if not [m for m in items(phase.get("milestones")) if text(m)]:
            add(BLOCKER, "PHASE_NO_MILESTONE", "Phase has no milestone.", pid)
        if not text(phase.get("gate")):
            add(BLOCKER, "PHASE_NO_GATE", "Phase has no exit gate criterion.", pid)
        for rid in items(phase.get("requirement_ids")):
            if rid not in req_ids:
                add(BLOCKER, "PHASE_UNKNOWN_REQ", f"Phase references unknown requirement '{rid}'.", pid)
            covered.add(rid)

    if phase_ids:
        for rid, prio in req_ids.items():
            if rid in covered:
                continue
            if prio == "M":
                add(BLOCKER, "REQ_UNCOVERED", "Must requirement is not planned in any phase.", rid)
            elif prio == "S":
                add(WARNING, "REQ_UNCOVERED", "Should requirement is not planned in any phase.", rid)

    # --- staffing -----------------------------------------------------------
    staffed: dict[str, float] = {pid: 0.0 for pid in phase_ids}
    for member in items(data.get("staffing_plan")):
        if not isinstance(member, dict) or not text(member.get("role")):
            add(BLOCKER, "STAFF_INCOMPLETE", "Each staffing entry needs a 'role'.")
            continue
        for pid, fte in mapping(member.get("fte_by_phase")).items():
            value = number(fte)
            if pid not in phase_ids:
                add(BLOCKER, "STAFF_UNKNOWN_PHASE", f"Unknown phase '{pid}'.", text(member.get("role")))
            elif value is None or value < 0:
                add(BLOCKER, "STAFF_FTE", "FTE must be a number >= 0.", text(member.get("role")))
            else:
                staffed[pid] += value
    for pid, total in staffed.items():
        if total <= 0:
            add(BLOCKER, "PHASE_UNSTAFFED", "No staffing allocated to this phase.", pid)

    # --- assumptions --------------------------------------------------------
    asm_status: dict[str, str] = {}
    for asm in items(data.get("assumptions")):
        if not isinstance(asm, dict):
            add(BLOCKER, "ASM_INVALID", "An assumption entry is not an object.")
            continue
        aid = text(asm.get("id"))
        status = asm.get("status")
        if not aid or not text(asm.get("text")):
            add(BLOCKER, "ASM_INCOMPLETE", "Assumption needs both 'id' and 'text'.", aid)
        if aid in asm_status:
            add(BLOCKER, "ASM_DUPLICATE_ID", f"Duplicate assumption id '{aid}'.", aid)
        asm_status[aid] = str(status)
        if status not in STATUSES:
            add(BLOCKER, "ASM_STATUS", f"Status must be one of {STATUSES}.", aid)
        if asm.get("category") not in CATEGORIES:
            add(WARNING, "ASM_CATEGORY", f"Category should be one of {CATEGORIES}.", aid)
        for rid in items(asm.get("requirement_ids")):
            if rid not in req_ids:
                add(WARNING, "ASM_UNKNOWN_REQ", f"Links to unknown requirement '{rid}'.", aid)
        if status == "blocked":
            add(BLOCKER, "ASM_BLOCKED", "Blocked assumption prevents sign-off.", aid)
        elif status == "needs-clarification" and not text(asm.get("owner")):
            add(WARNING, "ASM_NO_OWNER", "Open assumption has no owner to resolve it.", aid)

    # --- sign-off -----------------------------------------------------------
    signoff = mapping(data.get("signoff"))
    signed = signoff.get("signed") is True
    open_ids = [a for a, s in asm_status.items() if s == "needs-clarification"]
    if signed:
        for field in ("name", "role", "date"):
            if not text(signoff.get(field)):
                add(BLOCKER, "SIGNOFF_INCOMPLETE", f"Signed off but '{field}' is missing.", "signoff")
        accepted = set(items(signoff.get("accepted_open_items")))
        for aid in open_ids:
            if aid not in accepted:
                add(BLOCKER, "SIGNOFF_OPEN_ITEM",
                    "Signed off while assumption still needs clarification and was not explicitly accepted.", aid)
    elif open_ids:
        add(WARNING, "SIGNOFF_OPEN_ITEMS",
            f"{len(open_ids)} assumption(s) need clarification; the client must resolve or explicitly accept them.",
            ", ".join(open_ids))

    return _finish(findings, data, signoff)


def _finish(findings: list[dict[str, str]], data: dict[str, Any], signoff: dict[str, Any]) -> dict[str, Any]:
    blockers = [f for f in findings if f["severity"] == BLOCKER]
    if blockers:
        verdict = "NOT_READY"
    elif signoff.get("signed") is True:
        verdict = "SIGNED_OFF"
    else:
        verdict = "READY_FOR_SIGNOFF"
    return {
        "verdict": verdict,
        "blocker_count": len(blockers),
        "warning_count": len(findings) - len(blockers),
        "findings": findings,
        "metrics": metrics(data) if data else {},
    }
