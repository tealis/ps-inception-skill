# Process Studio Skillathon submission: Inception Phase Package

A Process Studio BYOS skill that fills the gap between the **implementation spec kit** that Process Studio produces and the **coding agent build**. It drafts an inception package the client can read, challenge and agree to, then checks the package is consistent before implementation starts.

Skill name: `inception-phase-package`

## What the skill does

1. Takes the spec kit and drafts one `inception.json`: description, implementation plan summary, requirements, assumptions, delivery plan, staffing plan.
2. Runs a deterministic check (`check_inception.py`): every Must requirement is planned, every phase has a milestone, a gate and staff, no blocked assumption, open assumptions have owners, sign-off is only valid if open items were explicitly accepted.
3. Renders a client-readable Markdown package (`render_inception.py`) with computed person-weeks.
4. Keeps the package current as client feedback arrives, then records sign-off and hands over to implementation.

## Repository layout (BYOS)

```text
ps-skill-inception/            <- repository root (this folder)
├── README.md                  <- outside the scanned folder
├── .gitignore                 <- outside the scanned folder
├── submission/                <- outside the scanned folder (impact slide text, video script, checklist)
├── tests/                     <- outside the scanned folder
└── skills/                    <- the folder to configure in BYOS
    └── inception-phase-package/
        ├── SKILL.md
        ├── scripts/           (stdlib-only Python, declared via allowed-tools: run_skill_script)
        ├── templates/example-inception.json
        └── references/inception-schema.md
```

Configure BYOS with branch `main` and folder `skills`. Nothing but skill directories lives under `skills/`.

## Try it

```bash
python3 -m unittest discover -s tests
cd skills/inception-phase-package
python3 scripts/check_inception.py --input templates/example-inception.json --output /tmp/check.json
python3 scripts/render_inception.py --input templates/example-inception.json --output /tmp/package.md
```

In Process Studio, connect the repo through BYOS, then ask: "Use inception-phase-package to draft the inception package from this spec kit", attach the spec kit, and follow the conversation.

## Reuse on another client

No client data is included. The example under `templates/` is fictional. To use it elsewhere, supply a different spec kit; phase names, roles and priorities are generated from the input and can be changed in conversation.

## Platform constraints respected

Python standard library only, no network, no subprocess, no `.sh` entry points, `allowed-tools` includes `run_skill_script`, name is lowercase-hyphenated and not a built-in. Unverified until synced: whether the name collides with a global skill, and the sync security scan result.
