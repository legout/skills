---
name: planning-contract
description: Canonical planning artifact and handoff contract. Use when classifying documents as research, ADRs, specs, plans, or tickets, mapping artifact paths, checking approval or execution readiness, or decomposing work into tasks.
---

# Planning Contract

Contract version: 1. Skills that shape, plan, or execute work load this canonical artifact and handoff contract by name rather than copying its rules. Locally authored; no upstream skill applies.

## Default artifact paths

| Destination | Owns |
| --- | --- |
| `project/research/` | investigations, design studies, probe reports — evidence |
| `project/adr/` | architectural decision records — why |
| `project/specs/` | behavioral contracts — what and acceptance |
| `project/plans/` | execution maps — how, decomposed |
| `project/tickets/` | local work items |
| `project/agents/` | workflow configuration, including the protected project mapping |
| root `CONTEXT.md` | single-context vocabulary; explicit multi-context projects use their owning context glossaries |

`project/` separates delivery artifacts from product documentation under `docs/`. The installer retains `docs/` if it detects any legacy artifact directory there. Follow the recorded project mapping. Never duplicate or migrate artifacts yourself; only an owner-requested `--migrate-namespace` moves directories and regenerates managed docs.

Directories are created lazily when real content exists for them. Setup never fabricates empty folders, placeholder glossaries, or fictional decisions.

## Artifact filenames

Specifications and plans use `YYYY-MM-DD-NNNN-slug.md` filenames:

- `YYYY-MM-DD` is the local calendar date when the work item is first written.
- `NNNN` is a zero-padded four-digit number from one shared sequence across the project's specs and plans directories (`project/specs/` and `project/plans/`; legacy `docs/specs/` and `docs/plans/`). Scan both directories for the highest existing numbered artifact and increment it; start at `0001` when none exists.
- `slug` is a short, lowercase kebab-case summary of the work item.
- A specification and its implementation plan for the same work item reuse the exact date-number-slug prefix; allocate the number once, not once per artifact.

Existing unnumbered artifacts are legacy names: do not rename them automatically or break their links. New specifications and plans, including plans derived from legacy specifications, use the convention above.

## Project mapping

The installer-managed project mapping lives in `project/agents/artifacts.md` (legacy: `docs/agents/artifacts.md`), linked from the project's root agent instructions.

- The mapping is declarative documentation read by humans and agents. It is never an executable configuration file; nothing interprets it as code or config.
- Explicit project mappings override these defaults. A conflict between a mapping and established paths requires an owner decision; never resolve it silently.
- A research document found under the specs directory is evidence of misclassification, not an established rule to copy. Route its content to research and link it from the owning artifact.
- Directory membership never grants approval. A mixed document is separated into evidence, behavior, and rationale with links; moving or rewriting existing content requires owner approval. No setup rerun moves existing documents, manufactures ADRs, or rewrites user notes automatically.

## Scoped authority

Glossaries own terminology; ADRs own accepted architectural constraints; specs own behavior and acceptance; plans and tickets own execution. No silent overrides across scopes. Reconcile current owner decisions into affected artifacts before dependent work proceeds.

## Specification sufficiency

For substantial work, could two independent implementers use the spec and its linked contracts, without the chat, choose different internals and still agree on every material observable outcome? If not, settle the difference in the spec before planning. A plan must not decide missing product behavior.

Give each independently rejectable outcome a stable reference and an observable pass/fail condition. One worked example may cover several criteria. This is not a quota for criteria, code, tests or document length.

## Shaping capture checkpoint

Before handing a shaped change to planning or implementation, assess and report:

1. **Vocabulary:** resolved new or changed terms are captured in the owning glossary. No new terms is a valid outcome; missing confirmed vocabulary is not silently skipped.
2. **Decisions:** assess consequential choices against all ADR criteria — costly to reverse, surprising without context, based on real alternatives. Record a qualifying approved choice as an ADR or present its proposed ADR for approval; otherwise report that no ADR is warranted.
3. **Behavior:** identify scope, non-goals, acceptance criteria, and the approved source.
4. **Uncertainty:** unresolved material decisions block the next execution handoff. Research and probes may continue within their authorized scope.

Capture may happen during discussion; the checkpoint catches omissions. Its result is recorded with the shaped design or execution handoff, not as another standalone checklist document.

## Approval

- Research is evidence, even when the owner accepts its findings. Acceptance of findings is not authorization to build.
- Specifications and plans state whether they are proposed or approved, with a reference to the owner's approval and the exact scope and revision approved.
- Do not invent approval from a file's location, an assistant-written status, or an unrelated "yes". One explicit owner approval may cover multiple named artifacts and actions; do not demand redundant ceremonial prompts.
- Probe approval does not authorize keeping probe code or implementing the product. Planning approval does not inherently authorize writers. Integration and publication retain separate gates.

## Execution readiness

Before dispatch, match the approved goal to its evidence and confirm the capture checkpoint and execution authority. Resolve material decisions first; check prerequisites and ownership where work depends on them.

Research alone, a draft specification, an ADR without behavioral acceptance, or a materially changed unapproved source cannot satisfy readiness. Report the specific missing prerequisite and route the work back to the skill that owns it. A material behavior, interface, or scope change invalidates the readiness of affected tasks until source and decomposition are reconciled and approved; unaffected tasks need no reapproval, and cosmetic edits need no new behavioral approval. This contract adds planning readiness on top of existing baseline, clean-worktree, independent-review, and integration checks; it replaces none of them.

## Work size and decomposition

- For a bounded change, one approved issue or short design is the handoff: **Goal** (who can do what, or what state changes), **evidence** (how to observe it and what independently establishes the expected result), **boundary** (non-goals and guarantees that must still hold). No separate spec or plan. The capture checkpoint still applies proportionately.
- For substantial work, link goals to approved criteria. Pin files, interfaces, owners and order only where coordination, a binding contract, risk or the project's executor requires them.
- When coordination requires tickets, they own the goal descriptions. Link to them instead of maintaining two editable copies.
- Parallel execution requires satisfied dependencies, stable consumed interfaces, and non-conflicting ownership. Distinct ticket files alone do not justify parallel writers. Contract-defining tasks are accepted before dependent tasks consume them.

## Installation and missing-contract behavior

Install this skill explicitly; the skills CLI does not resolve skill-to-skill dependencies.

Standalone installation:

```bash
npx skills add legout/skills --skill planning-contract --global --agent pi --yes --copy
```

Include `planning-contract` alongside consumers in global or project skill lists. If missing, consumers must stop and request its installation, not proceed on inherited or invented rules.

## Version and provenance

Consumers relying on changed semantics record their target contract version. At handoff, record the version and available installed provenance (e.g. catalog revision), or `unknown` if unavailable. This is not a package lock.
