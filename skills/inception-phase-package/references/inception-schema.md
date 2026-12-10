# inception.json structure

One JSON object with seven sections. Field names are exact.

```text
engagement     { title, client, version, date }
description    string
plan_summary   { summary: string, stack: string[], components: string[] }
requirements   [{ id, priority: "M"|"S"|"C", text, source }]
assumptions    [{ id, category: "business"|"technical"|"data"|"integration",
                  text, status: "validated"|"needs-clarification"|"blocked",
                  owner, requirement_ids?: string[], client_note? }]
delivery_plan  { phases: [{ id, name, duration_weeks (>0), milestones: string[] (>=1),
                            gate: string, requirement_ids: string[] }] }
staffing_plan  [{ role, fte_by_phase: { "<phase id>": number >= 0 } }]
signoff        { signed: boolean, name?, role?, date?, accepted_open_items?: string[] }
```

## Checks performed by `check_inception.py`

| Code | Severity | Meaning |
|---|---|---|
| SCHEMA_ROOT, SCHEMA_MISSING | blocker | Not an object, or a required section is empty |
| REQ_INCOMPLETE, REQ_DUPLICATE_ID, REQ_PRIORITY | blocker | Requirement lacks id/text, repeats an id, or has an invalid priority |
| REQ_UNCOVERED | blocker (M) / warning (S) | Requirement is not planned in any phase |
| PHASE_NO_ID, PHASE_DUPLICATE_ID, PHASE_DURATION, PHASE_NO_MILESTONE, PHASE_NO_GATE | blocker | Phase is incomplete |
| PHASE_UNKNOWN_REQ | blocker | Phase references a requirement id that does not exist |
| PHASE_UNSTAFFED | blocker | No staffing allocated in a phase |
| STAFF_INCOMPLETE, STAFF_UNKNOWN_PHASE, STAFF_FTE | blocker | Staffing entry is invalid |
| ASM_INCOMPLETE, ASM_DUPLICATE_ID, ASM_STATUS | blocker | Assumption is invalid |
| ASM_BLOCKED | blocker | A blocked assumption prevents sign-off |
| ASM_NO_OWNER | warning | Open assumption has nobody to resolve it |
| ASM_CATEGORY, ASM_UNKNOWN_REQ | warning | Unrecognised category or unknown linked requirement |
| SIGNOFF_OPEN_ITEMS | warning | Open assumptions exist and the package is not signed |
| SIGNOFF_INCOMPLETE, SIGNOFF_OPEN_ITEM | blocker | Signed without name, role, date, or with open items not explicitly accepted |

Verdict: any blocker gives `NOT_READY`. No blockers and `signoff.signed` true gives `SIGNED_OFF`. Otherwise `READY_FOR_SIGNOFF`.

Effort: for each role, sum over phases of `fte x duration_weeks` (person-weeks).
