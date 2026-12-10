# Submission checklist

Deadline: **14 November 2026, end of day** (submission form: https://wkf.ms/4sF75rF). Grand Finale 19 November.

## Before 14 Nov

- [ ] Enrol on YourLearning (Subscribe to this series), solo or team of up to 4.
- [ ] Read the Process Studio use guide and the BYOS limitations (Box).
- [ ] Push this folder to a GitHub repo. On IBM GHE a classic PAT with `repo` scope is needed even for public repos.
- [ ] In Process Studio (global instance), connect the repo via BYOS: branch `main`, folder `skills`.
- [ ] Confirm the skill syncs green (no "blocked" or "filtered" badge). If hidden, check: name collision with a global skill, security scan, `allowed-tools`.
- [ ] Run the skill in Process Studio on a spec kit and note what actually happens (needed for the video and for honest notes).
- [ ] Record the 3-minute demo video (`submission/video-script.md`).
- [ ] Build the one-slide impact summary (`submission/impact-slide-content.md`).
- [ ] Fill the form: skills file package, slide, video, participant name(s) and geo. Add optional GitHub branch link and notes for the review panel.

## Pre-flight (from the BYOS guide)

- [x] Scanned folder `skills/` contains only skill directories
- [x] `SKILL.md` has valid frontmatter (name, description)
- [x] Name is lowercase-hyphenated, unique in repo
- [x] `allowed-tools` includes `run_skill_script`
- [x] Scripts are stdlib only, `.py` entry points, no `.sh`
- [x] Bundle is tiny (well under 32 MB / 512 files)
- [ ] Name does not match a built-in skill (verify in Process Studio catalog)
- [ ] Sync security scan passes (verify after sync)

## Notes for the review panel (suggested)

Tested locally with unit tests (8 passing) on a fictional example. State here whether you also ran it in Process Studio and with what result.
