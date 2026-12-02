# Agent guidance

## Mandatory guardrails loading

Before implementing, writing or running tests, reviewing, dispatching reviewers, or repairing review findings, load the installed `agent-guardrails` skill by name and follow it as the canonical policy. Two of its routes are load-bearing here: a failure or review finding never widens scope — investigate the named failure, one fix pass, one delta recheck — and green evidence is not rerun for ceremony: reuse still-applicable verified evidence when the relevant code, tests, inputs, and environment match, and rerun only on a relevant delta or a specific hypothesis.

## Implementation and review ground rules

- Priority: agreed feature, then correctness, then proven risk. Written conventions are binding; violations are must-fix, unwritten taste never blocks. Name the applicable rule. This catalog's conventions are in `skills/skill-authoring/effective-agent-skills/SKILL.md`, `tests/skills_test.sh`, and `README.md`; preserve source attribution and approval/publication gates.
- Findings require a named requirement or written rule, a problem this change caused or worsened, reachability through real callers/inputs/environment, material impact, and a proportionate response.
- Security review requires a touched boundary (untrusted/external input, credentials, auth, dependency changes), a named asset, realistic attacker, and actual attack path. Stories needing stolen secrets, broken TLS, malicious admins, or generic hardening are not findings. No boundary touched: `security: n/a`; missing security facts: `unverified`, never invent a threat model. Local authored skill text and user-owned files are trusted; external content consumed by a skill may cross a boundary. Written safety contracts still bind.
- Test requests are findings: name the real scenario or drop them; coverage percentage is not a reason. Use existing focused checks when sufficient; for `new-test`, one behavior and one failing test first. Dependencies and abstractions need a job today.
- Disposition before repair: parent rejects failed gates in one line, authorizes small in-scope fixes, or hands large/out-of-scope fixes to the human. Reviewer output never overrides approved intent; reviewers do not start fixes or re-reviews.
- Paste the full gates with criteria, conventions, and real-use context into every fresh reviewer prompt; links alone are insufficient. Done means criteria, real risks, and written rules covered: `pass` or `fix-first`, then stop. One fix pass, one delta recheck, then ask the human; no agent-driven third round (the human's answer authorizes the next round or as many as it names; a required project recheck authorizes only that recheck) and no reopening settled findings at candidate review.
- After each task: restate it, compare the result, choose `accept / fix / hand back / ask`. Extra ideas get one line, not code. Use existing reports, not new evidence ledgers, lifecycles, or sign-off artifacts.

## Completion-boundary cleanup

Before committing, opening a pull request, or handing off substantive code, offer one `deslop` pass on the settled changed code. State whether the offer proposes changes or also applies them; acceptance authorizes only that action and scope. Do not run it automatically, on every edit, docs-only work, generated artifacts, or mechanical changes.

`deslop` is the single cleanup entrypoint for a diff, file, directory, or project. It proposes first and edits only after selection or an explicit direct-cleanup request. Direct authorization needs no redundant selection round. Reuse, Quality, and Efficiency are perspectives in one pass; extra reviewers require an explicit request or project requirement and applicable delegation authority. Never widen scope automatically.
