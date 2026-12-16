# Skills

Reusable [Agent Skills](https://agentskills.io/) published by [legout](https://github.com/legout).

## Install

Install one skill:

```bash
npx skills add legout/skills --skill systematic-debugging --global --agent pi --yes --copy
```

Install the complete catalog:

```bash
npx skills add legout/skills --skill '*' --global --agent pi --yes --copy
```

The catalog uses nested categories; skill names and `/skill:<name>` commands remain unchanged.

For structured document extraction, install both skills explicitly (the installer
does not resolve skill dependencies):

```bash
npx skills add legout/skills --skill document-extract --skill document-to-markdown --global --agent pi --yes --copy
```

Add `xlsx` only when workbook delivery is needed. These commands are user-run
installation steps, not permission for a skill to install dependencies automatically.

### Second Brain: choose one delivery

**Native** is the [catalog skill](skills/tools-and-research/second-brain/SKILL.md).
It requires a separately installed `second-brain` CLI, stable **>=0.1.0,<0.2.0**,
from [legout/second-brain](https://github.com/legout/second-brain). For an offline host,
take a wheel and its SHA-256 from that repository's
[releases](https://github.com/legout/second-brain/releases) and check the digest first.
Use Python 3.12+ with SQLite FTS5 (trigrams optional), and Git for sharing checks.

```bash
# CLI for the skill: put the tool bin directory on the host's PATH.
uv tool install git+https://github.com/legout/second-brain
sb --version
# Only for Python consumers: install separately in the application environment.
uv pip install --python .venv/bin/python git+https://github.com/legout/second-brain
```

For direct CLI use, replace the previous script prefix with `sb`; retain the
arguments. The skill uses its checked launcher, not a fallback. For Python
3.9–3.11 use the embedded skill from catalog tag `v0.8.0` in a separate
checkout. Finish pending jobs with their original tool first. Installation
never authorizes index changes or migration.

**Portable** is a separately built skill ZIP, not a knowledge bundle. Unpack
the verified ZIP in its own skill directory. Use the included instructions
and Python 3.12+ without a package install. Keep data separate. Local offline
checks do not establish cloud compatibility or session persistence.

### Cleanup migration — 0.2.0

`deslop` now covers both settled changes and wider cleanup. The separate `simplify-code` skill is retired; use `/skill:deslop` with the desired scope. When installing this revision, inspect any local customizations and manually remove obsolete installed `simplify-code` copies, then refresh skill discovery. Also remove or retarget host prompt templates that still invoke the retired skill, such as Pi's `~/.pi/agent/prompts/simplify-code.md`; its old mandatory-reviewer instructions must not survive the migration. Updating the catalog alone does not remove installed copies or templates. No compatibility wrapper or second automatic trigger is provided.

## Versioning

The whole catalog shares one semantic version in [`VERSION`](VERSION), starting at `0.1.0`. Individual skills do not have independent versions. [`CHANGELOG.md`](CHANGELOG.md) records notable changes; entries stay under **Unreleased** until release preparation. `VERSION` is the prepared version, not proof of publication: only the matching immutable Git tag (`vMAJOR.MINOR.PATCH`) identifies a released snapshot.

- **Patch:** corrections and clarifications that preserve supported workflows.
- **Minor:** new skills or backward-compatible capabilities.
- **Major:** incompatible skill names, invocation contracts, or required workflow changes. While the catalog is `0.x`, use a minor bump for incompatible changes and explain them in the changelog.

Catalog versions are independent of upstream pins in `sources.json`, that file's schema version, and any vendored tool versions. Do not synchronize those numbers. Installing from `main` continues to follow current catalog development.

### Release a catalog version

Use `make-release initial` for the first publication of the prepared `VERSION`; use `make-release patch|minor|major` thereafter. The skill requires a clean, synchronized default branch and approval of the exact release plan. Do not bundle unrelated local changes into a release.

1. For the first release, keep `VERSION` at `0.1.0`; later releases bump it according to the policy above.
2. Move Unreleased notes into `## <version> - <YYYY-MM-DD>` and leave an empty `## Unreleased` above it.
3. Run `bash tests/skills_test.sh` and `git diff --check`, plus any other required repository checks. No npm package or build step is needed for the catalog itself.
4. Commit the release metadata, push `main`, then create and push an annotated `v<version>` tag at that exact commit. Never move an existing release tag. A GitHub Release can carry the changelog notes under the same approved release plan.
5. Verify the remote branch and tag resolve to the intended commit before calling the version published.

Until the first tag is published, `0.1.0` remains unreleased. To inspect any published snapshot, clone this repository and check out its `v<version>` tag; no per-skill version registry is required.

## Catalog

### Engineering

- **`deslop`** — behavior-preserving KISS simplification for settled diffs, files, directories, or projects; proposals first, edits when authorized.
- **`modern-python`** — uv, Ruff, and ty setup or migration.
- **`systematic-debugging`** — reproducible root-cause diagnosis.
- **`test-diet`** — slim a test suite to behavior-proving tests; every deletion mapped to a surviving assertion and a caught fault, owner approval first.

### Skill authoring

- **`agent-md-refactor`** — concise agent instructions with scoped references.
- **`effective-agent-skills`** — Agent Skill authoring, review, and debugging.
- **`improve-skill`** — skill changes derived from agent-session evidence.
- **`project-formal-verification`** — explicitly requested invariant/model/code-verification recipe creation and maintenance.
- **`project-verification`** — portable per-project empirical verification recipes.
- **`skill-distribution-audit`** — reconcile intended skills, manifests, and a consumer's actual discovery.
- **`workflow-from-chats`** — durable preferences mined across recent chats.

### Tools and research

- **`chrome-cdp`** — approved control of an existing local Chrome session.
- **`document-extract`** — schema-driven PDF/image fields and records as evidence-backed JSON/CSV; reuses document-to-markdown and hands workbooks to xlsx.
- **`document-to-markdown`** — local-first, semantic-fidelity-first document conversion with structural parsing and approved vision escalation.
- **`docx`** — create and edit Word files with python-docx.
- **`pdf`** — create and change PDFs with pypdf and ReportLab.
- **`pptx`** — create and edit PowerPoint decks with python-pptx.
- **`xlsx`** — create and edit Excel workbooks with openpyxl.
- **`handoff`** — redacted handoff for a fresh agent session.
- **`last30days`** — recent social, community, video, GitHub, and web research.
- **`research`** — primary-source research captured in a repository note.
- **`second-brain`** — source-grounded local knowledge wiki and memory. Uses `web-to-markdown` for websites and `document-to-markdown` for local documents when available.
- **`web-to-markdown`** — source-linked Markdown from individual pages and bounded documentation sites, optionally using Crawlberg.
- **`marimo-notebook`** — file-based marimo notebooks.
- **`marimo-pair`** — live marimo-kernel collaboration.
- **`pi-custom-model`** — explicit custom Pi model registration.
- **`terminal-session-control`** — existing-target interaction in Herdr app/core (`herdr-app`, `hc`), legacy Herdr TUI (`herdr`), or cmux.

### Visualization

- **`archify`** — standalone interactive HTML diagrams.
- **`drawio-skill`** — precise editable draw.io diagrams.
- **`excalidraw`** — sketch-like editable Excalidraw diagrams.

### Workflow

- **`capture-project-vision`** — project vision and durable decisions.
- **`domain-modeling`** — active glossary and ADR maintenance.
- **`grilling`** — decision-tree stress testing, with optional domain docs.
- **`make-release`** — semver GitHub and optional PyPI releases.
- **`merge-worktree`** — worktree integration and cleanup.
- **`planning-contract`** — canonical planning artifact and handoff contract.
- **`prototype-question`** — disposable code for one design question.
- **`review-codebase-architecture`** — read-only module and seam review.
- **`shape-design`** — approved bounded design before implementation.
- **`verification-before-completion`** — fresh evidence before success claims.
- **`write-implementation-plan`** — executable plans from approved requirements.

### Writing

- **`doc-coauthoring`** — collaborative document discovery and drafting.
- **`documentation-writer`** — Diátaxis software documentation.
- **`humanizer`** — fact-preserving natural-language rewrites.

## Boundaries

- `deslop` owns both settled-change and broader cleanup: proposals by default, edits after selection or explicit direct authorization. Reuse, Quality, and Efficiency are perspectives, not mandatory reviewer jobs. Completion-boundary offers name the action and scope; acceptance never widens either.
- `test-diet` owns test-suite slimming and audits; `deslop` owns production-code cleanup. `agent-guardrails` still owns evidence budgets and when tests are added.
- `documentation-writer` owns document type and quality; `doc-coauthoring` owns collaborative drafting.
- `marimo-notebook` edits files; `marimo-pair` works through a live kernel.
- `effective-agent-skills` covers general authoring; `improve-skill` requires session evidence; `skill-distribution-audit` checks distribution and consumer discovery when requested.
- `project-verification` generates and maintains empirical journey recipes; `project-formal-verification` does the same for named invariants and formal checks. Project-local `verify-...` recipes supply the selected commands, not a new mandatory phase. Both generators require an explicit creation/maintenance request; formal generation requires the installed `agent-guardrails` skill. `agent-guardrails` and `verification-before-completion` still own when evidence is required and what it proves.
- `improve-skill` targets one skill/session; `workflow-from-chats` mines cross-cutting preferences across recent chats.
- `research` follows durable claims to primary sources; `last30days` measures recent community discussion and sentiment.
- `review-codebase-architecture` identifies candidates; `shape-design` settles one.
- `grilling` owns the stress-test interview; `domain-modeling` owns glossary and ADR updates; `shape-design` owns the approved design or specification.
- `archify` produces interactive HTML, `drawio-skill` produces precise editable diagrams, and `excalidraw` produces sketch-like canvases.

## Workflow

```text
review architecture ─┐
capture vision ──────┼─> shape design <-> domain modeling (glossary / optional ADR)
grilling ────────────┘          |
                               ├─ bounded design ───────────────────────> foreman -> merge
                               ├─ architectural spec -> thin plan ──────┤
                               └─ architectural spec -> tracker tickets ┘

shape design -> prototype spike -> shape design

unexpected failure -> systematic-debugging
completion claim   -> verification-before-completion
```

ADRs explain why; specifications define behavior and acceptance; plans define executable units. Tracker tickets replace—rather than duplicate—the plan when durable coordination is required.

Multi-task implementation is owned by [Foreman](https://github.com/legout/foreman), a separate repository: GitHub issues become reviewed pull requests through worker sessions on Herdr, Paseo, or BB. It replaced the retired `orchestrate-implementation` skill; `merge-worktree` and `land-changes` still own integration and cleanup for a finished worktree.

## Provenance

[`UPSTREAM_ADOPTION.md`](UPSTREAM_ADOPTION.md) records adoption decisions. [`sources.json`](sources.json) records pinned file-level provenance, and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) carries applicable notices.

`bash scripts/check-skill-sources.sh` verifies pinned paths and vendored hashes;
upstream branch movement is reported as a warning. Run
`bash scripts/check-skill-sources.sh --strict-upstream` for an explicit freshness
audit that fails when adopted branches have advanced. Review compare links and
update only adopted file relationships; do not move pins just to silence drift.

```bash
bash scripts/check-skill-sources.sh
```

## Development

To check the real Second Brain integration and build Portable from the same
verified wheel, use Python 3.12 and offline-capable uv. Use a new ZIP path
for each build and record its SHA-256. Without both inputs the default
catalog run tests Native refusal and version boundaries only; CI reports
the missing real-wheel check as skipped. Supplying only one input is an error.

```bash
export SB_WHEEL=/path/to/second_brain-0.1.0-py3-none-any.whl
export SB_WHEEL_SHA256='replace-with-the-trusted-digest'
bash tests/skills_test.sh
python3 scripts/build_second_brain.py "$SB_WHEEL" "$SB_WHEEL_SHA256" second-brain-portable-0.1.0.zip
```

General catalog checks:

```bash
for f in tests/skills_test.sh scripts/check-skill-sources.sh; do
  bash -n "$f" || exit 1
done
bash tests/skills_test.sh
# Focused stdlib-only draw.io validator contract.
python3 tests/drawio_skills_test.py
# Office real-file checks require uv and LibreOffice; optional output directory keeps previews.
uv run --no-project tests/office_skills_test.py
# Synthetic PDF artifact/export checks and routing verdicts; no private inputs or model inference required.
# The routing-verdict test needs npx/uvx and skips without them.
uv run --script tests/document_to_markdown_test.py
uv run --script tests/document_extract_test.py
# Pinned-source integrity; add --strict-upstream for a deliberate freshness audit.
bash scripts/check-skill-sources.sh
git diff --check
```

## License

Original material is [MIT](LICENSE). Adopted material remains under the licenses listed in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
