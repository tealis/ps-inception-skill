# Demo video: full narration text (about 3:00)

Pacing: about 140 words per minute. Read it once with a timer and trim if you run over. Text in *italics* is an on-screen action, not spoken.

Replace anything in [brackets] with what actually happened in your run. Only say what you really tested.

---

## 0:00-0:25 | The gap (show the impact slide)

*Show the slide, point to the flow strip.*

"When Process Studio produces the implementation spec kit, the next step is the coding agent. But in between, the client has not yet agreed the scope, the plan or the staffing. The spec kit is precise, but it is written for machines, so the client cannot easily challenge it. Wrong assumptions then surface after the build has started, when change is expensive. This skill closes that gap."

(about 70 words)

## 0:25-0:45 | The skill (show SKILL.md in the repo)

*Show the name, description and allowed-tools in SKILL.md, then the scripts folder.*

"It is one Bring Your Own Skill, called inception-phase-package. It guides a conversation that drafts the inception package, and it ships two small Python scripts that use only the standard library, so the checks are deterministic and not left to the model."

(about 50 words)

## 0:45-1:30 | Drafting the package (Process Studio chat)

*Show the prompt, then the result scrolling.*

"Here is Process Studio with the skill connected. I give it the implementation spec kit for a fictional claims intake portal, and ask it to draft the inception package. It produces a description, a summary of the implementation plan, requirements with must, should and could priorities, assumptions with an owner and a status, a draft delivery plan with phases, milestones and exit gates, and a draft staffing plan with roles and FTE per phase. Effort only, no prices. Anything it infers, it lists as an assumption."

(about 85 words)

## 1:30-2:10 | The deterministic check

*Show the check result: verdict, then the findings.*

"Now the check script runs. The verdict is [ready for sign-off, with warnings]. It found that assumption A-03 has no owner, and that two assumptions still need clarification. It also confirms that every must requirement is planned in a phase, and that every phase has a milestone, an exit gate and staff. This is not a model opinion. It is a script, so the same package gives the same answer every time."

(about 80 words)

## 2:10-2:40 | Client feedback

*Type the feedback prompt, then show the diff of what changed.*

"Now the client replies. Assumption A-02 is confirmed, and we add a QA engineer in the hardening phase. Only the affected fields change. The version number goes up, the check and the render run again, and the person-week totals are recalculated by the script, not by the model. The team can see exactly what changed."

(about 65 words)

## 2:40-3:00 | Package and sign-off

*Show the rendered Markdown package, then the agreement status section.*

"The client now reads one clean package. Sign-off is only valid when a name, role and date are recorded, and when any open assumption has been explicitly accepted. Then the validated package goes to the coding agent. It is reusable on any account, and the repository holds no client data."

(about 55 words)

---

## Honest-scope line (say it, or put it in the review notes)

"I tested this in Process Studio on a fictional example. [Add: what you ran, and anything you did not run, for example the sign-off step or a real client spec kit.]"

## Total

About 405 words, which fits 3:00 at a calm pace. If you run long, cut the sentence listing the draft sections in the 0:45 segment first.
