#!/usr/bin/env python3
"""sb.py — second-brain CLI: OKF v0.2 Markdown bundle plus a rebuildable SQLite FTS5 index.

Stdlib only. Markdown is the source of truth; directory index.md blocks and
index.db are generated views that `index` rebuilds. Run `sb.py <command> --help`
for flags. Keep the adjacent sb_lib/ package with this entry point.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sb_lib.common import (
    PAGE_FOLDERS,
    VALID_STATUS,
    VALID_TYPES,
    is_bundle,
    vault_lock,
    vault_root,
)
from sb_lib.doctor import cmd_doctor
from sb_lib.graph import cmd_graph
from sb_lib.index import (
    cmd_eval,
    cmd_index,
    cmd_search,
)
from sb_lib.maintenance import (
    cmd_dedup,
    cmd_lint,
    cmd_orphans,
    cmd_share,
)
from sb_lib.repair import cmd_repair
from sb_lib.selftest import cmd_selftest
from sb_lib.write import (
    cmd_add,
    cmd_capture,
    cmd_idea,
    cmd_init,
    cmd_page,
    cmd_retract,
    cmd_verify,
    init_languages,
    portable_preflight,
    read_body,
    read_retract_value,
)

WRITERS = {"init", "index", "add", "idea", "page", "capture", "verify", "retract"}


def main() -> int:
    vault_help = "Bundle path (default: $SECOND_BRAIN_DIR or ~/second-brain)"
    ap = argparse.ArgumentParser(prog="sb", description="second-brain CLI (OKF v0.2 + sqlite FTS5)")
    ap.add_argument("--vault", help=vault_help)
    # Accept --vault after the subcommand too; SUPPRESS keeps a top-level value.
    vault_flag = argparse.ArgumentParser(add_help=False)
    vault_flag.add_argument("--vault", default=argparse.SUPPRESS, help=vault_help)
    sub = ap.add_subparsers(dest="cmd", required=True)
    add_parser = sub.add_parser
    sub.add_parser = lambda *a, **kw: add_parser(*a, parents=[vault_flag], **kw)
    ap_init = sub.add_parser("init", help="create an OKF bundle and print the AGENTS.md hook")
    ap_init.add_argument("--language",
                         help="wiki language for a new schema.md, e.g. de; never rewrites an existing one")
    ap_init.add_argument("--search-languages",
                         help="comma-separated languages readers search in, e.g. de,en (alias upkeep)")
    sub.add_parser("index", help="rebuild Markdown directory indexes and the FTS5 index")
    sp = sub.add_parser("search", help="full-text search; plain terms match any word, best first")
    sp.add_argument("query")
    sp.add_argument("-n", "--limit", type=int, default=5)
    sp.add_argument("--all", action="store_true", help="include deprecated entries")
    sp.add_argument("--fts", action="store_true", help="treat the query as raw FTS5 MATCH syntax")
    sp.add_argument("--passages", action="store_true",
                    help="show matching heading sections with path#anchor instead of whole files; plain words "
                         "without an exact match are also looked up as parts of longer words")
    sp.add_argument("--personal", action="store_true",
                    help="include personal/ notes; only when the owner asked for them")
    ap_eval = sub.add_parser("eval", help="read-only hit@k and MRR@10 for the current search ranking")
    ap_eval.add_argument("cases", help="JSONL with q and gold vault-relative Markdown paths")
    ap_add = sub.add_parser("add", help="create a dated OKF note with sources and links")
    ap_add.add_argument("title")
    ap_add.add_argument("-t", "--type", default="observation",
                        help=f"free-form OKF type (OKF §4.1); common: {', '.join(VALID_TYPES)}; "
                             "page kinds are rejected (use `page`)")
    ap_add.add_argument("-g", "--tags", default="")
    body_input = ap_add.add_mutually_exclusive_group()
    body_input.add_argument("-b", "--body", default="")
    body_input.add_argument("--body-file", help="Markdown fragment file, or '-' to read stdin")
    ap_add.add_argument("--related", action="append", default=[],
                        help="related Markdown path relative to the bundle (repeatable)")
    ap_add.add_argument("--status", default="stable", choices=VALID_STATUS)
    ap_add.add_argument("--supersedes", default="", help="bundle-relative path of the concept being replaced")
    ap_add.add_argument("--source", action="append", default=[], help="OKF source URL (repeatable)")
    ap_page = sub.add_parser("page", help="create or explicitly revise a canonical wiki page")
    ap_page.add_argument("kind", choices=tuple(PAGE_FOLDERS))
    ap_page.add_argument("title")
    ap_page.add_argument("--body-file", required=True, help="complete Markdown body; '-' reads stdin")
    ap_page.add_argument("--source", action="append", default=[], help="source URL or file:// path (repeatable)")
    ap_page.add_argument("--related", action="append", default=[], help="bundle-relative evidence/related note (repeatable)")
    ap_page.add_argument("--tags", help="replace tags; omit to retain existing tags, or pass '' to clear")
    ap_page.add_argument("--status", choices=("draft", "stable"),
                         help="default: draft for a new page; a revision keeps the current status")
    ap_page.add_argument("--expect-sha256", default="",
                         help="current page hash; required to revise, and finds a page whose title changed")
    ap_page.add_argument("--reason", default="", help="required change reason for revisions")
    ap_page.add_argument("--drop-evidence", action="store_true",
                         help="allow a revision to remove previous --related/--source evidence")
    ap_page.add_argument("--alias", action="append",
                         help="search alias (repeatable); replaces the list, omit to keep it, '' clears it")
    ap_capture = sub.add_parser("capture", help="repeat-safe source snapshot; never overwrite older captures")
    ap_capture.add_argument("title")
    ap_capture.add_argument("--source", required=True,
                            help="original URL or existing file:// path; with --source-id a portable address "
                                 "(repo:<path>, s3://, msgraph:drives/<d>/items/<i>, https:// without query)")
    ap_capture.add_argument("--source-id",
                            help="chosen, location-independent source ID reused for every version "
                                 "(portable capture; never derived from a file name or hash)")
    ap_capture.add_argument("--source-version",
                            help="external version, e.g. an S3 VersionId (needs --source-id)")
    ap_capture.add_argument("--project-root",
                            help="root for repo: addresses (default: the bundle's parent); never stored")
    ap_capture.add_argument("--body-file", required=True, help="captured source text, '-' reads stdin")
    ap_capture.add_argument("--original", help="original file for hashing/linking; left in place by default")
    ap_capture.add_argument("--archive-original", action="store_true",
                            help="preserve an attached/downloaded original in _raw/; requires --original")
    ap_capture.add_argument("--scope", choices=("full", "excerpt"), default="excerpt",
                            help="attested completeness of supplied text (default: excerpt)")
    ap_idea = sub.add_parser("idea", help="capture an idea as a dated draft insight")
    ap_idea.add_argument("text")
    ap_idea.add_argument("-g", "--tags", default="")
    ap_v = sub.add_parser("verify", help="record verification (OKF §5.2/§5.3 trust tier)")
    ap_v.add_argument("path", help="bundle-relative concept path")
    ap_v.add_argument("--by", required=True,
                      help="reviewer actor: human:<id> only after a real human review, else agent:<id>")
    sub.add_parser("doctor", help="read-only diagnosis of index drift, local sources and integration gaps")
    ap_repair = sub.add_parser("repair", help="plan the confirmed migration of legacy chains to portable twins; "
                                              "writes only with --mapping and --apply")
    ap_repair.add_argument("--mapping", help="owner-confirmed private JSON Lines mapping (outside the bundle)")
    ap_repair.add_argument("--write-mapping", help="create a new private mapping template outside the bundle")
    ap_repair.add_argument("--apply", action="store_true",
                           help="with --mapping: back up, write twins, switch links and log under the lock")
    ap_repair.add_argument("--project-root", help="root for repo: addresses (default: the bundle's parent)")
    ap_lint = sub.add_parser("lint", help="broken links and OKF/health report; exits 1 on structural defects")
    ap_lint.add_argument("--fix", action="store_true", help="rebuild generated indexes and FTS only")
    ap_lint.add_argument("--share", action="store_true",
                         help="read-only check of the Git index before sharing: blocks tracked databases, "
                              "personal/ files, local paths and links leaving the bundle; never prints values")
    ap_lint.add_argument("--project-root",
                         help="with --share: root for repo: originals (default: the bundle's parent)")
    sub.add_parser("orphans", help="files without inbound links; uncited captures listed first")
    ap_graph = sub.add_parser("graph", help="read-only relations: neighbors, path, impact, contradictions")
    ap_graph.add_argument("action", choices=("neighbors", "path", "impact", "contradictions"),
                          help="impact: what to recheck when a file changes (evidence, definitions, "
                               "derivations, dependencies, older versions; not navigation)")
    ap_graph.add_argument("paths", nargs="*", help="bundle-relative or printed paths (path takes two)")
    ap_dd = sub.add_parser("dedup", help="find near-duplicate pairs")
    ap_dd.add_argument("-t", "--threshold", type=float, default=0.75)
    sub.add_parser("selftest", help="round-trip checks in a temporary bundle")
    ap_retract = sub.add_parser("retract", help="remove a value from every bundle text file; the value comes "
                                                "from stdin or a hidden prompt, never an argument")
    ap_retract.add_argument("--apply", action="store_true",
                            help="rewrite the files with [RETRACTED], log it, rebuild the index and recheck; "
                                 "without it only report")
    for writer in (ap_add, ap_page, ap_capture, ap_idea):
        writer.add_argument("--origin-project", action="append", default=[],
                            help="origin project ID, not applicability or vault scope (repeatable)")
    for writer in (ap_add, ap_page):
        writer.add_argument("--stale-after", default="",
                            help="ISO date/time after which the claim needs rechecking")
    args = ap.parse_args()

    try:
        vault = Path(args.vault).expanduser() if args.vault else vault_root()
        if args.cmd == "doctor":
            if not is_bundle(vault):
                sys.exit("[sb] doctor: no bundle here; check --vault")
            return cmd_doctor(vault)
    except (OSError, RuntimeError, ValueError):
        if args.cmd == "doctor":
            sys.exit("[sb] doctor: cannot open bundle; check --vault and permissions")
        raise
    if args.cmd == "selftest":
        if args.vault:
            sys.exit("[sb] selftest uses temporary bundles; drop --vault")
        return cmd_selftest()
    # The standalone package can leave a partially published bundle.
    pending = vault / ".history" / "sb-pages" / "open"
    if pending.exists() or pending.is_symlink():
        sys.exit("[sb] unfinished page batch; finish it with the original tool before switching")
    # lint --share judges the Git index, so the working tree's bundle markers do not decide.
    if args.cmd != "init" and not (args.cmd == "lint" and args.share) and not is_bundle(vault):
        sys.exit(f"[sb] no second-brain bundle at {vault}; check --vault and the working directory, "
                 f"or create it once with: sb.py --vault {vault} init")
    handler = {
        "init": lambda: cmd_init(vault, args.language, args.search_languages),
        "index": lambda: cmd_index(vault),
        "search": lambda: cmd_search(vault, args.query, args.limit, args.all, args.fts, args.personal,
                                     args.passages),
        "eval": lambda: cmd_eval(vault, Path(args.cases).expanduser()),
        "add": lambda: cmd_add(vault, args),
        "page": lambda: cmd_page(vault, args),
        "capture": lambda: cmd_capture(vault, args),
        "idea": lambda: cmd_idea(vault, args.text, args),
        "verify": lambda: cmd_verify(vault, args.path, args.by),
        "lint": lambda: (cmd_share(vault, args.project_root) if args.share else cmd_lint(vault, args.fix)),
        "orphans": lambda: cmd_orphans(vault),
        "graph": lambda: cmd_graph(vault, args.action, args.paths),
        "dedup": lambda: cmd_dedup(vault, args.threshold),
        "retract": lambda: cmd_retract(vault, args.retract_value, args.apply),
        "repair": lambda: cmd_repair(vault, args.mapping, args.write_mapping, args.apply, args.project_root),
    }[args.cmd]
    if getattr(args, "body_file", None) is not None:
        # Read input before taking the lock so a slow stdin cannot block other sessions.
        args.body_text = read_body(args.body_file)
    if args.cmd == "retract":
        args.retract_value = read_retract_value()  # Same reason: read stdin before the lock.
    if args.cmd == "lint" and (args.share and args.fix or args.project_root and not args.share):
        sys.exit("[sb] lint: --share is read-only (no --fix); --project-root needs --share")
    if args.cmd == "repair" and (args.apply and not args.mapping or args.apply and args.write_mapping):
        sys.exit("[sb] repair: --apply needs --mapping and cannot be combined with --write-mapping")
    if args.cmd == "repair" and args.apply:
        with vault_lock(vault):
            return handler()
    try:
        if args.cmd == "capture":
            portable_preflight(vault, args)  # A refused source must not create even the lock file.
        if args.cmd == "init":
            init_languages(args.language, args.search_languages)
    except ValueError as exc:
        sys.exit(f"[sb] {args.cmd}: {exc}")
    if args.cmd == "init" and (args.language is not None or args.search_languages is not None) and is_bundle(vault):
        return handler()  # Refuses without writing, so it takes no lock (no .sb.lock either).
    if args.cmd in WRITERS or args.cmd == "lint" and args.fix:
        vault.mkdir(parents=True, exist_ok=True)
        with vault_lock(vault):
            return handler()
    return handler()


if __name__ == "__main__":
    sys.exit(main())
