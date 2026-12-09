---
name: shape-design
description: Shape an idea into an approved bounded design or architectural specification before implementation, using targeted questions, alternatives, and explicit gates.
---

# Design Shaping

> Combines [`obra/superpowers` brainstorming](https://github.com/obra/superpowers/blob/b36e0829c6d0140e93cfef2ca599b1b07d4a7797/skills/brainstorming/SKILL.md) with selected techniques from [`mattpocock/skills` grilling](https://github.com/mattpocock/skills/blob/3cca18b368ae95cdbdebbff572ccafa662551015/skills/productivity/grilling/SKILL.md) and [`domain-modeling`](https://github.com/mattpocock/skills/blob/3cca18b368ae95cdbdebbff572ccafa662551015/skills/engineering/domain-modeling/SKILL.md) (all MIT). The dedicated `grilling` and `domain-modeling` skills own those full workflows. Exact pins are recorded in `sources.json`.
>
> Data-shape, boundary, idempotency, and shared-state analysis are adapted from Cursor's [`poteto-mode`](https://github.com/cursor/plugins/tree/93b00b89ef425a9c1bac0d0b317dfc49c930ac99/pstack/skills/poteto-mode) at commit `93b00b89ef425a9c1bac0d0b317dfc49c930ac99` (MIT, Copyright (c) 2026 Cursor).

Classify the request before implementation. Load the [`planning-contract`](../planning-contract/SKILL.md) skill (Contract version: 1) first: it owns artifact classification, scoped authority, approvals, and handoff readiness. If it is not installed, stop and request installing `planning-contract` rather than proceeding on inherited or invented rules; never assume automatic dependency resolution.

- **Spike:** classify and approve a feasibility question, then hand the disposable probe to `prototype-question`.
- **Bounded:** change an existing, understood flow with a short in-chat design.
- **Architectural:** create or reshape modules, interfaces, cross-cutting behavior, or behavior with many interacting rules; produce a written specification with observable acceptance examples.

Choose the lightest path that can settle the goal safely. Escalate for a concrete consequence, such as a changed public contract or irreversible migration, not for uncertainty or file count alone.

## Shared intake

1. Read project instructions, relevant files, recent changes, and any established context map or decision records.
2. Resolve factual questions from the repo first.
3. Ask the owner only about decisions that change the outcome, scope or risk; give a recommendation.
4. Challenge ambiguous domain terms with concrete scenarios. Invoke `domain-modeling` only when actively changing the glossary or recording an ADR.
5. State non-goals and observable success criteria.

Invoke `grilling` only for an explicit stress-test or grill request. Ordinary shaping stops when the material choices needed for an approved design are settled; it does not exhaust every branch.

## Capture checkpoint

Before handing a shaped change to planning or implementation, run the capture checkpoint defined in `planning-contract` — the sole canonical procedure; never restate or re-edit its vocabulary, decision, behavior, or uncertainty steps here. Record the outcome with the handoff itself, never as a standalone checklist document. Consumer routes: capture resolved vocabulary through `domain-modeling` (lazily, per its own rules) and take consequential decisions to its ADR criteria rather than manufacturing an ADR for every question.

Record the contract version and the available installed provenance, or `unknown`, with the handoff.

## Spike

Present the question and cheapest valid probe in 2–3 sentences, then get approval. Invoke `prototype-question` with the approved question, evidence threshold, constraints, and cleanup expectation. Consume its verdict as design evidence and return to shaping; file a durable probe report as research evidence per `planning-contract` paths — never in the specs directory. Keeping prototype code is a new bounded or architectural request; `shape-design` owns that reclassification.

## Bounded change

Use the bounded handoff in `planning-contract`: show one observable example and what is out of scope. An issue that already has the owner's approval for that outcome needs no second design. Run the capture checkpoint proportionately; do not mutate without explicit approval. Hand the approved source on: in a Foreman project (`.foreman/profile` exists) to the Foreman (`/factory-job` for one bounded change, `/to-issues` for a plan); otherwise ask the owner how to execute it. Do not implement it here.

## Architectural change

1. Propose 2–3 viable approaches with trade-offs; recommend one.
2. Present the design in reviewable sections: architecture, interfaces, data flow, failures, migration, and testing.
3. Obtain approval for the complete design.
4. Write the approved specification to the repository's established location — `project/specs/` by default (legacy `docs/specs/`), adjusted by the project mapping in `project/agents/artifacts.md` (legacy `docs/agents/artifacts.md`) — using the [`planning-contract`](../planning-contract/SKILL.md) filename convention `YYYY-MM-DD-NNNN-slug.md`, and mark it approved with a reference to the owner's approval and the exact scope and revision approved.
5. Self-review for placeholders, contradictions, ambiguity, and excess scope.
6. Ask the user to review the written specification.
7. After approval, invoke `write-implementation-plan`—not an implementation skill.

An ADR records why a durable choice was made; it never replaces the specification. The specification owns behavior, invariants, interfaces, and acceptance examples. The implementation plan owns only task boundaries, order, ownership, and verification.

## Design quality

Each module should have one clear purpose, a small stable interface, explicit dependencies, and an independently testable seam. Follow existing patterns unless a targeted change is needed for the approved goal. Apply YAGNI to every approach.

Apply the heavier techniques below only when the problem warrants them; routine bounded changes keep boring local code:

- For stateful or branch-heavy behavior, name the data shape first and the simplest organizing structure that removes repeated shape assumptions or makes illegal states unrepresentable — a state machine, table, typed model, or reducer. Never add structure that does not delete branches, assumptions, or invalid states.
- For a new requirement reshaping an existing design, describe the target as if the requirement had been foundational, then compare it with the minimum safe migration from current code.
- Validate external input at each system boundary and keep trusted internal logic direct; do not duplicate boundary guards throughout the core.
- For commands, jobs, migrations, and lifecycle operations, address retries and make the operation idempotent — an accidental re-run converges to the same end state. When a named ordering or state invariant has a material gap in existing evidence, propose one bounded formal check; use an existing project recipe, or explicitly scope recipe creation through [`project-formal-verification`](../../skill-authoring/project-formal-verification/SKILL.md). A state machine alone is not a reason to add a checker.
- Try to remove shared mutable state before adding locks or serialization.

The artifact scales with task size; the approval gate does not.
