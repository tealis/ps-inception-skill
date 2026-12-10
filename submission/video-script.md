# 3-minute demo video script (outline)

Target 3:00. Screen-record Process Studio with the skill connected.

| Time | Show | Say |
|---|---|---|
| 0:00-0:25 | Slide: spec kit -> ? -> coding agent | The gap: the spec kit is ready, but the client has not agreed scope, plan or staffing. Problems appear after build starts. |
| 0:25-0:45 | SKILL.md in the repo (name, description, allowed-tools) | One BYOS skill, `inception-phase-package`, with two stdlib-only scripts. |
| 0:45-1:30 | Process Studio chat: attach the example spec kit, invoke the skill | The skill drafts the description, plan summary, requirements, assumptions, delivery and staffing plan. |
| 1:30-2:10 | Check result with warnings | The script finds that open assumption A-03 has no owner and two assumptions still need clarification. This is deterministic, not a guess. |
| 2:10-2:40 | Give client feedback: "A-02 is validated, add a QA engineer in hardening" | Only affected fields change, the version bumps, check and render run again, totals are computed by the script. |
| 2:40-3:00 | Rendered package, then sign-off status | The client reads one package. Sign-off is only valid when open items are explicitly accepted. Then it goes to the coding agent. |

Checklist: no client data on screen; show the fictional example; say what you did not test live.
