---
name: shape-design
description: Shape an idea into an approved bounded design or architectural specification before implementation, using targeted questions, alternatives, and explicit gates.
---

# Design Shaping

> Combines [`obra/superpowers` brainstorming](https://github.com/obra/superpowers/blob/b36e0829c6d0140e93cfef2ca599b1b07d4a7797/skills/brainstorming/SKILL.md) with selected techniques from [`mattpocock/skills` grilling](https://github.com/mattpocock/skills/blob/3cca18b368ae95cdbdebbff572ccafa662551015/skills/productivity/grilling/SKILL.md) and [`domain-modeling`](https://github.com/mattpocock/skills/blob/3cca18b368ae95cdbdebbff572ccafa662551015/skills/engineering/domain-modeling/SKILL.md) (all MIT). The dedicated `grilling` and `domain-modeling` skills own those full workflows. Exact pins are recorded in `sources.json`.
>
> Data-shape, boundary, idempotency, and shared-state analysis are adapted from Cursor's [`poteto-mode`](https://github.com/cursor/plugins/tree/93b00b89ef425a9c1bac0d0b317dfc49c930ac99/pstack/skills/poteto-mode) at commit `93b00b89ef425a9c1bac0d0b317dfc49c930ac99` (MIT, Copyright (c) 2026 Cursor).

Before implementation, load [`planning-contract`](../planning-contract/SKILL.md) (Contract version: 1) by name for classification, authority, approval and handoff. If missing, stop and request installation; never assume dependency resolution.

- **Spike:** classify and approve a feasibility question, then hand the disposable probe to `prototype-question`.
- **Bounded:** change an existing, understood flow with a short in-chat design.
- **Architectural:** create or reshape modules, interfaces, cross-cutting behavior, or behavior with many interacting rules; produce a written specification with observable acceptance examples.

Choose the lightest safe path. A changed public contract or irreversible migration warrants depth; file count alone does not.

For a new product, propose the smallest **MVP** worth keeping: one user, one real end-to-end task, one observable result. Reuse working parts. Distinguish it from a disposable prototype, an extension to an existing flow, or hardening for real use. These are goals, not mandatory stages.

## Shared intake

1. Read project instructions, relevant files, recent changes, and any established context map or decision records.
2. Resolve factual questions from the repo first.
3. Resolve choices affecting this outcome, safety or costly-to-reverse contracts now. Separate release decisions from options best settled by trying the result. Recommend the simplest supported behavior; ask before narrowing approved scope.
4. Challenge ambiguous domain terms with concrete scenarios. Invoke `domain-modeling` only when actively changing the glossary or recording an ADR.
5. Show how to try the result, what must hold from day one and what is deliberately out of scope.

Use `grilling` only on request. Stop when the material choices for this scope are settled.

## Capture checkpoint

Before planning or implementation, run the `planning-contract` capture checkpoint. Use `domain-modeling` for confirmed glossary changes and qualifying ADRs. Record the outcome, contract version and installed provenance (or `unknown`) in the handoff, not a separate checklist.

## Spike

Present the question and cheapest valid probe in 2–3 sentences, then get approval. Invoke `prototype-question` with the approved question, evidence threshold, constraints, and cleanup expectation. Consume its verdict as design evidence and return to shaping; file a durable probe report as research evidence per `planning-contract` paths — never in the specs directory. Keeping prototype code is a new bounded or architectural request; `shape-design` owns that reclassification.

## Bounded change

Use the bounded handoff in `planning-contract`: show one observable example and what is out of scope. An issue that already has the owner's approval for that outcome needs no second design. Run the capture checkpoint proportionately; do not mutate without explicit approval. Hand the approved source on: in a Foreman project (`.foreman/profile` exists) to the Foreman (`/foreman-job` for one bounded change, `/to-issues` for a plan); otherwise ask the owner how to execute it. Do not implement it here.

## Architectural change

1. Propose 2–3 viable approaches with trade-offs; recommend one.
2. Present architecture, interfaces, data flow, failures, migration and testing as applicable. Trace a representative input through the public boundary to output and persisted state. Specify relevant data shapes, units, defaults, errors, invariants and compatibility. For state changes show what remains visible after failure, retry or migration. Keep internal choices free.
3. Give acceptance examples with starting state, action and independently expected result. Include the counterexample most likely to fool a plausible implementation. Use a short signature, command, payload or code example when prose leaves a material ambiguity. Distinguish binding details from illustrations; don't prewrite the implementation.
4. Apply the `planning-contract` specification sufficiency check. For example, “safe retry” leaves open whether readers see half a batch. Resolve material choices with the owner, not the planner. Check for contradictions, placeholders and excess scope.
5. Obtain approval for the complete design. Write the spec at the mapped `project/specs/` (legacy `docs/specs/`) path using `YYYY-MM-DD-NNNN-slug.md`. A requested early draft stays proposed, with open choices explicit. Mark approved only with the owner's reference, scope and revision.
6. Ask the owner to review the written spec. After approval invoke `write-implementation-plan`, not an implementation skill.

## Design quality

Each module should have one clear purpose, a small stable interface, explicit dependencies, and an independently testable seam. Follow existing patterns unless a targeted change is needed for the approved goal. Apply YAGNI to every approach.

Use these techniques only where warranted:

- For stateful or branch-heavy behavior, name the data shape first and the simplest organizing structure that removes repeated shape assumptions or makes illegal states unrepresentable — a state machine, table, typed model, or reducer. Never add structure that does not delete branches, assumptions, or invalid states.
- For a new requirement reshaping an existing design, describe the target as if the requirement had been foundational, then compare it with the minimum safe migration from current code.
- Validate external input at each system boundary and keep trusted internal logic direct; do not duplicate boundary guards throughout the core.
- For commands, jobs, migrations, and lifecycle operations, address retries and make the operation idempotent — an accidental re-run converges to the same end state. When a named ordering or state invariant has a material gap in existing evidence, propose one bounded formal check; use an existing project recipe, or explicitly scope recipe creation through [`project-formal-verification`](../../skill-authoring/project-formal-verification/SKILL.md). A state machine alone is not a reason to add a checker.
- Try to remove shared mutable state before adding locks or serialization.

The artifact scales with task size; the approval gate does not.
