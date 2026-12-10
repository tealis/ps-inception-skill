# One-slide business impact summary (content draft)

Put this on a single slide. Replace anything in [brackets] with your own facts. Do not invent numbers: the kick-off brief says reasoning counts, invented numbers do not.

**Title:** Inception Phase Package: agree scope, plan and staffing with the client before the agent builds

**Who and when:** Engagement lead and architect, after Process Studio produces the implementation spec kit and before the coding agent starts.

**Problem:** The spec kit is precise but written for machines. Clients cannot easily read it, so wrong assumptions, missing scope and unrealistic plans surface after build has started, when change is expensive. Teams hand-write the proposal, plan and staffing each time, differently each time.

**What shifts:**
- The client gets one readable package: description, plan summary, requirements, assumptions, draft delivery plan and staffing plan.
- Every Must requirement is traceable to a phase; every open assumption has an owner; sign-off is only valid when open items are explicitly accepted.
- Client feedback is folded in as versioned changes rather than rewritten documents.
- [Your estimate, with reasoning: e.g. "drafting moves from [X] to [Y] because ..."]

**Why not just a prompt:** A script checks the package deterministically (coverage, gates, staffing per phase, blocked assumptions, sign-off rules) and computes person-weeks, so the agreed numbers are not LLM arithmetic.

**Reuse:** Works from any spec kit; no client data inside; example is fictional; inputs, outputs and version are documented in SKILL.md.

**How it would be used:** [One sentence about the client scenario you have in mind.]
