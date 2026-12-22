---
name: verification-before-completion
description: Use when about to claim work is complete, fixed, or passing, or before committing or creating PRs - inspect verification evidence matching each claim, freshly run or still-applicable, before any success claim
---

> Adapted from [`obra/superpowers`](https://github.com/obra/superpowers/tree/b36e0829c6d0140e93cfef2ca599b1b07d4a7797/skills/verification-before-completion) at commit `b36e0829c6d0140e93cfef2ca599b1b07d4a7797` (MIT).
>
> Same-surface proof discipline is adapted from Cursor's [`poteto-mode`](https://github.com/cursor/plugins/tree/93b00b89ef425a9c1bac0d0b317dfc49c930ac99/pstack/skills/poteto-mode) at commit `93b00b89ef425a9c1bac0d0b317dfc49c930ac99` (MIT, Copyright (c) 2026 Cursor).

# Verification before completion

```
NO COMPLETION CLAIMS WITHOUT VERIFICATION EVIDENCE MATCHING THE CLAIM
```

Before a success claim, commit, or PR:

1. State the claim and prove it on the surface it names. A prototype answers a question; an MVP demonstrates the agreed journey; an extension proves its change; hardening proves named failure cases. A preview reports how to try the observed result and what remains unchecked. It does not certify acceptance, merge or release readiness.
2. Run the focused check or reuse passing evidence when relevant code, tests, inputs, dependencies and environment still match. No duplicate checks or coverage quotas. Required project gates still apply. Current-state claims (a service running now, an artifact present now) need current observation.
3. Read its full relevant output and check exit status and failure counts.
4. Inspect the VCS diff for delegated or file-changing work.
5. Restate the approved task in one sentence, compare the result against its requirements and written conventions, and choose `accept / fix / hand back / ask`. Extra ideas get one line, not code. Disposition reviewer findings before repairing: reject failed gates, fix small in-scope violations, hand large/out-of-scope work to the human. One fix pass and one delta recheck; unresolved findings go to the human, whose answer authorizes the next round or as many as it names.
6. Report the actual result with evidence. If a check fails or was not run, say so, and name what remains unverified. Handoffs, commits, and identical-content merges do not invalidate still-applicable evidence; a rerun needs a relevant delta or a specific hypothesis, not a "final" label.

Evidence must match the claim's surface: compilation proves compilation, and a unit test proves only the behavior it exercises. Match examples to their claim — rendered UI for UI claims, a built or installed CLI for CLI claims, a restart-and-read for persistence claims, and transformed data plus stale-path checks for migration claims. Tests do not prove a build, lint does not prove types, code changes do not prove a bug is fixed, and an agent report does not prove its work. A regression test is credible only after the intended red/green behavior is observed when practical. A model-check result covers the stated model and bounds; a code-level check or proof covers its stated obligations and assumptions. A code claim based on a separate model also needs confirmed correspondence to the relevant current source, including working-tree changes. Generated-input tests remain empirical, and static checks prove only their declared contracts. Unknown, interrupted, or incomplete results are not passes.

Never weaken assertions, skip failing checks, present stale or never-run checks as proof, or use “should”, “probably”, or “seems” as a substitute for evidence. A failing check does not authorize broader suites, relaxed expectations, or repeat-until-green: investigate the named failure, then stop or escalate.
