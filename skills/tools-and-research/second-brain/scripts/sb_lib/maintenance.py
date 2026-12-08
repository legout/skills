"""Bundle validation, graph checks and deduplication."""

from __future__ import annotations

import datetime as dt
from itertools import combinations
import os
import re
import sqlite3
import sys
from pathlib import Path
from .common import (
    FTS_COLUMNS,
    VALID_STATUS,
    WIKILINK_RE,
    fts_layout,
    db_path,
    is_personal,
    markdown_outside_code,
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
            if fts_layout(con) != FTS_COLUMNS:
                return True  # An older layout, e.g. with a relevance column, needs a rebuild.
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
    print(f"[sb] lint: {len(broken)} broken links, {len(unsupported_wikilinks)} unsupported wikilinks, "
          f"{len(drifted_indexes)} index drift, FTS {'drift' if stale_fts else 'current'}, "
          f"{len(untyped)} without type, {len(bad_status) + len(bad_dates)} invalid metadata, "
          f"{drafts} draft, {deprecated} deprecated, {len(stale)} stale")
    for p, value in bad_status:
        print(f"    invalid status: {p.relative_to(vault)} -> {value!r}; use one of {', '.join(VALID_STATUS)}")
    for p, value in bad_dates:
        print(f"    invalid stale_after: {p.relative_to(vault)} -> {value!r}; use an ISO date or date-time")
    for p, label, target in broken:
        print(f"    broken: {p.relative_to(vault)} -> [{label}]({target})")
    for p, target in unsupported_wikilinks:
        print(f"    unsupported wikilink: {p.relative_to(vault)} -> [[{target}]]; use [text](path.md)")
    for rel in untyped:
        print(f"    without type: {rel}")
    for rel in stale:
        print(f"    stale: {rel}")
    for path in drifted_indexes:
        print(f"    index drift: {path.relative_to(vault)}")
    if stale_fts:
        print(f"    FTS drift: {db_path(vault).name} missing or does not match Markdown files")
    if fix and (drifted_indexes or stale_fts):
        print("[sb] --fix: rebuilding generated indexes and FTS; source notes are unchanged")
        cmd_index(vault)
        print("[sb] --fix: rechecking after the rebuild")
        return cmd_lint(vault, False)  # Generated indexes may have held the broken links.
    # Drafts, deprecations and expiry are states to review, not structural defects.
    defects = (broken or unsupported_wikilinks or untyped or bad_status or bad_dates
               or drifted_indexes or stale_fts)
    return 1 if defects else 0

def cmd_orphans(vault: Path) -> int:
    vault = vault.resolve()
    inbound: set[str] = set()
    files = [p for p in note_files(vault) if not is_personal(vault, p)]
    for p, text in iter_concepts(vault):
        for _, target in md_links(text):
            resolved = resolve_link(vault, p, target).resolve()
            if resolved.is_relative_to(vault):
                inbound.add(os.path.realpath(resolved))
    orphans = [p for p in files if os.path.realpath(p) not in inbound]
    print(f"[sb] {len(orphans)} orphan(s) without inbound links (integration candidates):")
    for p in orphans:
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
