---
name: write-implementation-plan
description: Turn an approved specification or multi-step requirement into an executable, verifiable implementation plan before code changes.
---

# Implementation Planning

> Adapted from [`obra/superpowers`](https://github.com/obra/superpowers/tree/b36e0829c6d0140e93cfef2ca599b1b07d4a7797/skills/writing-plans) at commit `b36e0829c6d0140e93cfef2ca599b1b07d4a7797` (MIT). Verifiable-unit sequencing and migration cleanup are adapted from Cursor's [`poteto-mode`](https://github.com/cursor/plugins/tree/93b00b89ef425a9c1bac0d0b317dfc49c930ac99/pstack/skills/poteto-mode) at commit `93b00b89ef425a9c1bac0d0b317dfc49c930ac99` (MIT, Copyright (c) 2026 Cursor). Tracer-bullet slicing and the wide-refactor expand–contract exception are adapted from Matt Pocock's [`to-tickets`](https://github.com/mattpocock/skills/blob/3cca18b368ae95cdbdebbff572ccafa662551015/skills/engineering/to-tickets/SKILL.md) at commit `3cca18b368ae95cdbdebbff572ccafa662551015` (MIT, Copyright (c) 2026 Matt Pocock).

Write for an implementer with no conversational context. Specifications own behavior; this plan owns only execution decomposition, per the scoped authority in [`planning-contract`](../planning-contract/SKILL.md) (Contract version: 1). If that contract skill is not installed, stop and request installing `planning-contract` rather than planning on inherited or invented rules; never assume automatic dependency resolution.

## Artifact policy

- For one bounded change under one owner, skip a plan file and pass the approved in-chat design directly to its executor: the Foreman (`/foreman-job`) in a Foreman project (`.foreman/profile` exists), otherwise the owner's chosen route; the capture-checkpoint outcome still applies proportionately.
- For architectural or multi-step work, write the smallest plan that exposes dependencies, ownership, integration order, and verification.
- Split independent subsystems into separate plans instead of producing one huge plan.
- When a plan file is needed, use the [`planning-contract`](../planning-contract/SKILL.md) filename convention `YYYY-MM-DD-NNNN-slug.md`. Reuse the source specification's exact prefix for its plan; otherwise allocate the next number from the shared sequence across the project's specs and plans directories (`project/specs/` and `project/plans/`; legacy `docs/specs/` and `docs/plans/`).
- Create tracker tickets only when the user asks for them, an established tracker requires them, or coordination must outlive the current run. Publish each task as a ticket; tickets own the canonical task bodies, and a thin overview may link to them, but never maintain duplicate editable task definitions.

## Lean verification default

Choose the cheapest check against an approved example or trusted reference. Exercise the real interface and read back persisted state where relevant. Reuse a suitable test or `verify-<project>` journey. A cheap, stable bug reproduction goes red first. For new work, specify the expected result up front, not a batch of failing tests. Assign a lasting test for a named regression risk.

Size the evidence to the change:
- **low risk** — use a focused existing check or diff for mechanical changes; for a behavior-preserving refactor compare representative public outputs to the known-good baseline.
- **normal risk** — verify the supported behavior at one stable public boundary. Don't repeat it at every layer.
- **high risk** — check the concrete failure at the boundary, before later work can obscure it. For a destructive migration, prove data preservation before deleting the old path. For a security change, use the actual trust boundary and preserve written safety guarantees.

For a formal claim, name the property, code correspondence, bounds, assumptions and tool configuration. If a new recipe is needed, scope its creation separately through `project-verification` or [`project-formal-verification`](../../skill-authoring/project-formal-verification/SKILL.md).

Reuse passing evidence while the relevant code, inputs and environment still match. Mandatory project/CI gates and exact-head requirements bind. Request a review only for a named risk the evidence cannot settle or an explicit requirement; give the reviewer the criteria, written rules and real-use context. One fix pass and one delta-only recheck; unresolved blockers go to the owner, not another automatic round.

## Preflight

1. Read the approved specification, project instructions, relevant code/tests, and any established domain glossary or decision records.
2. **Readiness gate:** require an approved behavioral source per `planning-contract` — an approved specification or its bounded-change equivalent; research findings and probe verdicts are evidence, not sources. If it is missing, stop, report the specific missing prerequisite, and route the work back to `shape-design`.
3. Stop if requirements conflict or a material owner decision is unresolved.
4. A material behavior, interface, or scope change discovered during planning returns to `shape-design`: update the source, obtain approval for the changed scope and revision, and block affected tasks until the source and decomposition are reconciled per the contract's readiness rule.
5. Identify files, responsibilities, interfaces, dependencies, and integration order; find blocking first steps, independent workstreams, shared write targets, and the smallest safe decomposition. Combine steps that share one behavior and validation boundary; prefer one sequential owner when decomposition adds review or coordination overhead. Mark tasks ready for parallel execution only per the contract's parallel-execution rule.
6. Follow established project conventions; do not hide unrelated refactoring in the plan.

Use the repository's established plan location. If none exists, propose a location or a runtime-managed artifact and get approval before creating a new documentation convention.

## Plan and goal slices

Link the approved source, scope, revision, approval and capture outcome. Map every criterion to a goal without copying the spec.

For product work, lead with **First usable version**: who can do what, how to try it on safe data, the expected result, essential protections and explicit exclusions. Put only necessary prerequisites ahead of it. Show this path as soon as it works; keep later approved extensions and hardening in their own goals. A preview is not a new ticket, approval stop or substitute for acceptance.

Keep one owner on an end-to-end result. Split when one result can be accepted independently, another owner needs a stable interface, or a risky intermediate state must be verified before proceeding. Setup, prefactoring and documentation stay with the result that needs them unless they meet the same split rule. A task is a verifiable outcome, not a checklist of edits.

**Wide refactors are the exception.** One mechanical change (rename a column, retype a shared symbol) whose blast radius spans the codebase has no green vertical slice. Sequence it as expand–contract: add the new form beside the old; migrate call sites in batches sized by blast radius, each batch its own task blocked by the expand and green because the old form still exists; delete the old form in a final task blocked by every migrate batch. If even batches cannot stay green, keep the sequence on a shared integration branch and promise green only at the final integrate-and-verify task; judge per-task coherence against that branch, not main.

For each goal state the observable result, risk and evidence. Separate phase from risk: a migration in an MVP still needs preservation proof. Name a separate tester or verifier only for a specific independence need or required gate. Pin files only for coordination or binding requirements.

Acceptance belongs to the goal. Add a separate final verification task only for a claim that first becomes observable on the integrated result, or when the project requires one. Exercise that result on its real surface. Don't duplicate a journey already proven on the applicable artifact.

Internal migrations sequence replacement, caller migration, verification, legacy-path deletion, and a stale-reference search inside one cleanup; any transitional compatibility names its real consumer and its removal condition.

## Quality gate

Before handoff, check that every approved criterion has evidence, dependent interfaces agree, and the sequence stays coherent at its declared boundaries. State residual risks and the contract version and installed provenance (or `unknown`). For an existing executor, retain its required handoff fields and verification gates. In particular, if Foreman's installed `/to-issues` requires task numbers, exact files, risk classes, focused commands and a final verifier, supply them there rather than imposing them on every project.

Present the plan for user approval. After approval, hand it on: in a Foreman project with `/to-issues <plan>`, whose issues carry the approved source reference, capture-checkpoint outcome, and contract provenance; otherwise to the owner's chosen executor with the same records. Do not create a second execution router.
