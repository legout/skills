"""Bundle validation, graph checks and deduplication."""

from __future__ import annotations

import datetime as dt
from itertools import combinations
import os
import re
import sqlite3
import sys
import urllib.parse
from pathlib import Path
from .common import (
    FTS_COLUMNS,
    PAGE_FOLDERS,
    VALID_STATUS,
    WIKILINK_RE,
    PASSAGE_COLUMNS,
    EMPTY_FRAGMENT,
    _capture_fields,
    capture_anchors,
    previous_capture_link,
    superseded_by_link,
    fts_layout,
    passage_layout,
    db_path,
    is_personal,
    markdown_outside_code,
    md_link_targets,
    md_links,
    note_files,
    parse_instant,
    parse_note,
    resolve_link,
)
from .index import (
    cmd_index,
    index_catalog,
    render_index,
)

def iter_concepts(vault: Path):
    for p in note_files(vault):
        yield p, p.read_text(encoding="utf-8", errors="replace")

def is_capture(vault: Path, path: Path) -> bool:
    # Captures live under sources/; older ones carry `type: source` wherever they are.
    return (path.relative_to(vault).parts[0] == "sources"
            or _capture_fields(path).get("type") == "source")

def citation_target(vault: Path, src: Path, path: str, fragment: str) -> tuple[Path, str] | None:
    """(capture, anchor) when a link with a fragment points to a capture: an evidence anchor
    (spec 0006 B1). Any other link, including a capture link without fragment, gives None."""
    if not fragment:
        return None
    if fragment == EMPTY_FRAGMENT:
        fragment = ""  # `capture.md#`: an evidence anchor with nothing to resolve; refused below.
    resolved = resolve_link(vault, src, path).resolve()
    if not resolved.is_relative_to(vault) or not resolved.is_file() or not is_capture(vault, resolved):
        return None
    return resolved, urllib.parse.unquote(fragment)

def resolve_citation(vault: Path, src: Path, path: str, fragment: str) -> tuple[Path, str] | None:
    """Like citation_target, but the anchor must occur exactly once in the capture's text."""
    target = citation_target(vault, src, path, fragment)
    if target is not None:
        capture, anchor = target
        count = capture_anchors(capture.read_text(encoding="utf-8", errors="replace")).get(anchor, 0) if anchor else 0
        if count != 1:
            where = capture.relative_to(vault).as_posix()
            what = "is empty" if not anchor else "is missing" if not count else f"occurs {count} times"
            raise ValueError(f"anchor #{anchor} {what} in {where}; cite a unique heading of its captured text")
    return target

def citation_problems(vault: Path, src: Path, text: str) -> list[str]:
    """One message per evidence anchor in text that is missing or ambiguous."""
    problems = []
    for label, path, fragment in md_link_targets(text):
        try:
            resolve_citation(vault, src, path, fragment)
        except ValueError as exc:
            problems.append(f"[{label}]({path}#{fragment.replace(EMPTY_FRAGMENT, '')}): {exc}")
    return problems

def citation_set(vault: Path, src: Path, text: str) -> set[str]:
    """Evidence anchors in text as `capture-path#anchor`, bundle-relative, valid or not."""
    found = set()
    for _, path, fragment in md_link_targets(text):
        target = citation_target(vault, src, path, fragment)
        if target is not None:
            found.add(f"{target[0].relative_to(vault).as_posix()}#{target[1]}")
    return found

def inbound_targets(vault: Path) -> tuple[set[str], set[str]]:
    """Realpaths reached by any file's links, and those reached from a note or page.

    A later snapshot's `## Previous capture` link names its predecessor; that is
    history, not a citation, so it does not count toward integration.
    """
    linked: set[str] = set()
    cited: set[str] = set()
    for p, text in iter_concepts(vault):
        capture = is_capture(vault, p)
        for _, target in md_links(text):
            resolved = resolve_link(vault, p, target).resolve()
            if not resolved.is_relative_to(vault):
                continue
            real = os.path.realpath(resolved)
            linked.add(real)
            if not capture:
                cited.add(real)
    return linked, cited

def uncited_captures(vault: Path) -> list[Path]:
    """Captures that no note or page links: a capture is not integration."""
    _, cited = inbound_targets(vault)
    return [p for p in note_files(vault) if not is_personal(vault, p) and is_capture(vault, p)
            and os.path.realpath(p) not in cited]

def successor_map(vault: Path) -> dict[str, str]:
    """realpath -> realpath of what replaces it: a later snapshot or a superseding note.

    Only the generated trailing sections count (`## Previous capture`, `Superseded by`),
    never quoted examples; personal/ is owner territory and never read here.
    """
    successors: dict[str, str] = {}
    for p in note_files(vault):
        if is_personal(vault, p):
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if is_capture(vault, p):
            link = previous_capture_link(text)
            forward = False  # a snapshot links back to the predecessor it replaces
        elif parse_note(p, vault).get("status") == "deprecated":
            link = superseded_by_link(text)
            forward = True  # a deprecated note links forward to its successor
        else:
            continue
        if link:
            resolved = resolve_link(vault, p, link).resolve()
            if resolved.is_relative_to(vault) and not is_personal(vault, resolved):
                old, new = (p, resolved) if forward else (resolved, p)
                successors.setdefault(os.path.realpath(old), os.path.realpath(new))
    return successors

def superseded_evidence(vault: Path) -> list[tuple[str, str, str]]:
    """Maintained pages citing evidence that a newer snapshot or note replaces without citing the newer one."""
    successors = successor_map(vault)
    if not successors:
        return []
    folders = {folder.casefold() for folder in PAGE_FOLDERS.values()}
    findings = []
    for p, text in iter_concepts(vault):
        if p.relative_to(vault).parts[0].casefold() not in folders:
            continue
        targets = set()
        for _, target in md_links(text):
            resolved = resolve_link(vault, p, target).resolve()
            if resolved.is_relative_to(vault):
                targets.add(os.path.realpath(resolved))
        for target in sorted(targets):
            current, seen = target, set()
            while current in successors and current not in seen:  # stop on a hand-made cycle
                seen.add(current)
                current = successors[current]
            if current != target and current not in targets:
                findings.append((p.relative_to(vault).as_posix(),
                                 os.path.relpath(target, vault), os.path.relpath(current, vault)))
    return findings

def index_drift(vault: Path, catalog: dict[Path, list[dict]]) -> list[Path]:
    return [directory / "index.md" for directory in catalog
            if not (directory / "index.md").exists()
            or (directory / "index.md").read_text(encoding="utf-8", errors="replace")
            != render_index(vault, directory, catalog)]

def fts_drift(vault: Path) -> bool:
    db = db_path(vault)
    if not db.exists():
        return True
    columns = FTS_COLUMNS
    try:
        con = sqlite3.connect(db)
        try:
            if fts_layout(con) != FTS_COLUMNS or passage_layout(con) != PASSAGE_COLUMNS:
                return True  # An older layout, e.g. without passages, needs a rebuild.
            indexed = {row[0]: tuple(row[1:]) for row in con.execute(
                "SELECT " + ", ".join(columns) + " FROM notes"
            )}
        finally:
            con.close()
    except sqlite3.DatabaseError:
        return True
    current = {}
    for path in note_files(vault):  # Same set index writes, personal/ included.
        note = parse_note(path, vault)
        current[note["path"]] = tuple(note[column] for column in columns[1:])
    return indexed != current

def cmd_lint(vault: Path, fix: bool) -> int:
    vault = vault.resolve()
    broken: list[tuple[Path, str, str]] = []
    from .graph import relation_problems  # graph imports this module; import late.
    bad_citations: list[tuple[Path, str]] = []
    bad_relations: list[tuple[Path, str]] = []
    untyped, unsupported_wikilinks, stale, drafts, deprecated = [], [], [], 0, 0
    bad_status: list[tuple[Path, str]] = []
    bad_dates: list[tuple[Path, str]] = []
    now = dt.datetime.now(dt.timezone.utc)
    for p, text in iter_concepts(vault):
        meta = parse_note(p, vault)
        personal = p.relative_to(vault).parts[0] == "personal"
        if not meta.get("type") and not personal:
            untyped.append(p.relative_to(vault))
        quoted = meta["type"] == "source" or personal  # Captures and owner text keep their own markup.
        if not quoted:
            unsupported_wikilinks.extend((p, target) for target in WIKILINK_RE.findall(markdown_outside_code(text)))
        if meta["status"] and meta["status"] not in VALID_STATUS:
            bad_status.append((p, meta["status"]))
        if meta.get("status") == "draft":
            drafts += 1
        if meta.get("status") == "deprecated":
            deprecated += 1
        sa = meta.get("stale_after") or ""
        inst = parse_instant(sa) if sa else None
        if sa and inst is None:
            bad_dates.append((p, sa))
        if inst and now >= inst:
            stale.append(p.relative_to(vault))
        if quoted:
            continue
        bad_citations.extend((p, problem) for problem in citation_problems(vault, p, text))
        bad_relations.extend((p, problem) for problem in relation_problems(vault, p, text))
        for label, target in md_links(text):
            resolved = resolve_link(vault, p, target).resolve()
            if not resolved.is_relative_to(vault) or not resolved.exists():
                broken.append((p, label, target))
    catalog = index_catalog(vault)
    for directory in catalog:
        index = directory / "index.md"
        if not index.exists():
            continue
        text = index.read_text(encoding="utf-8", errors="replace")
        for label, target in md_links(text):
            resolved = resolve_link(vault, index, target).resolve()
            if not resolved.is_relative_to(vault) or not resolved.exists():
                broken.append((index, label, target))
    drifted_indexes = index_drift(vault, catalog)
    stale_fts = fts_drift(vault)
    uncited = uncited_captures(vault)
    superseded = superseded_evidence(vault)
    print(f"[sb] lint: {len(broken)} broken links, {len(bad_citations)} invalid evidence anchor(s), "
          f"{len(bad_relations)} invalid relation(s), "
          f"{len(unsupported_wikilinks)} unsupported wikilinks, "
          f"{len(drifted_indexes)} index drift, FTS {'drift' if stale_fts else 'current'}, "
          f"{len(untyped)} without type, {len(bad_status) + len(bad_dates)} invalid metadata, "
          f"{drafts} draft, {deprecated} deprecated, {len(stale)} stale, "
          f"{len(superseded)} page(s) citing superseded evidence, {len(uncited)} uncited capture(s)")
    for p, value in bad_status:
        print(f"    invalid status: {p.relative_to(vault)} -> {value!r}; use one of {', '.join(VALID_STATUS)}")
    for p, value in bad_dates:
        print(f"    invalid stale_after: {p.relative_to(vault)} -> {value!r}; use an ISO date or date-time")
    for p, label, target in broken:
        print(f"    broken: {p.relative_to(vault)} -> [{label}]({target})")
    for p, problem in bad_citations:
        print(f"    invalid evidence anchor: {p.relative_to(vault)} -> {problem}")
    for p, problem in bad_relations:
        print(f"    invalid relation: {p.relative_to(vault)} -> {problem}")
    for p, target in unsupported_wikilinks:
        print(f"    unsupported wikilink: {p.relative_to(vault)} -> [[{target}]]; use [text](path.md)")
    for rel in untyped:
        print(f"    without type: {rel}")
    for rel in stale:
        print(f"    stale: {rel}")
    for page, cited, current in superseded:
        print(f"    superseded evidence: {page} cites {cited}; current is {current}")
    for p in uncited:
        print(f"    uncited capture: {p.relative_to(vault)}")
    for path in drifted_indexes:
        print(f"    index drift: {path.relative_to(vault)}")
    if stale_fts:
        print(f"    FTS drift: {db_path(vault).name} missing, in an older layout or not matching the "
              "Markdown files; an authorized `index` run rebuilds it")
    if fix and (drifted_indexes or stale_fts):
        print("[sb] --fix: rebuilding generated indexes and FTS; source notes are unchanged")
        cmd_index(vault)
        print("[sb] --fix: rechecking after the rebuild")
        return cmd_lint(vault, False)  # Generated indexes may have held the broken links.
    # Drafts, deprecations and expiry are states to review, not structural defects.
    defects = (broken or bad_citations or bad_relations or unsupported_wikilinks or untyped or bad_status or bad_dates
               or drifted_indexes or stale_fts)
    return 1 if defects else 0

def cmd_orphans(vault: Path) -> int:
    vault = vault.resolve()
    linked, cited = inbound_targets(vault)
    files = [p for p in note_files(vault) if not is_personal(vault, p)]
    captures = [p for p in files if is_capture(vault, p) and os.path.realpath(p) not in cited]
    uncited = {os.path.realpath(p) for p in captures}
    others = [p for p in files if os.path.realpath(p) not in linked and os.path.realpath(p) not in uncited]
    hint = " (capture is not integration; compile or defer explicitly)" if captures else ""
    print(f"[sb] {len(captures) + len(others)} orphan(s) without inbound links: "
          f"{len(captures)} capture(s) not cited by any note or page{hint}")
    for p in captures:
        print(f"    capture: {p.relative_to(vault)}")
    for p in others:
        print(f"    {p.relative_to(vault)}")
    return 0

def shingles(text: str, n: int = 3) -> set[tuple[str, ...]]:
    # Drop the H1: duplicates often have different titles but identical bodies.
    text = re.sub(r"^#\s+.+$\n?", "", text, count=1, flags=re.M)
    words = re.findall(r"\w+", text.lower())
    return {tuple(words[i:i + n]) for i in range(max(0, len(words) - n + 1))}

def cmd_dedup(vault: Path, threshold: float) -> int:
    # Find candidate pairs through a shingle inverted index, then use Jaccard.
    # Only candidate pairs incur O(n²) work; suitable for a few thousand concepts.
    if not 0 <= threshold <= 1:
        sys.exit("[sb] --threshold must be between 0 and 1")
    vault = vault.resolve()
    entries = []
    index: dict[tuple[str, ...], list[int]] = {}
    for p in note_files(vault):
        meta = parse_note(p, vault)
        if meta.get("status") == "deprecated":
            continue
        i = len(entries)
        entries.append((p, shingles(meta.get("body", ""))))
        for sh in entries[-1][1]:
            index.setdefault(sh, []).append(i)
    pairs: set[tuple[int, int]] = set()
    for bucket in index.values():
        pairs.update(combinations(bucket, 2))
    found = 0
    for a, b in sorted(pairs):
        sa, sb = entries[a][1], entries[b][1]
        if not sa or not sb:
            continue
        jac = len(sa & sb) / len(sa | sb)
        if jac >= threshold:
            found += 1
            print(f"    {jac:.0%}  {entries[a][0].relative_to(vault)}  ~  {entries[b][0].relative_to(vault)}")
    print(f"[sb] {found} duplicate pair(s) >= {threshold:.0%} similarity "
          "(resolve by supersession, not deletion)")
    return 0
