"""Bundle validation, graph checks and deduplication."""

from __future__ import annotations

import datetime as dt
import os
import posixpath
import re
import sqlite3
import subprocess
import sys
import urllib.parse
from itertools import combinations
from pathlib import Path

from .common import (
    EMPTY_FRAGMENT,
    EXTERNAL_SCHEME_RE,
    FTS_COLUMNS,
    LINK_RE,
    PAGE_FOLDERS,
    PASSAGE_COLUMNS,
    VALID_STATUS,
    WIKILINK_RE,
    _capture_fields,
    _frontmatter_fields,
    capture_anchors,
    db_path,
    fts_layout,
    is_personal,
    markdown_outside_code,
    md_link_targets,
    md_links,
    note_files,
    parse_instant,
    parse_note,
    passage_layout,
    passage_rows,
    previous_capture_link,
    replaced_captures,
    resolve_link,
    strip_capture_tail,
    superseded_by_link,
)
from .index import (
    cmd_index,
    index_catalog,
    index_rows,
    render_index,
    replaced_only_indexes,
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
    replaced = replaced_captures(vault)  # Its twin carries the citations now.
    return [p for p in note_files(vault) if not is_personal(vault, p) and is_capture(vault, p)
            and os.path.realpath(p) not in cited and p.relative_to(vault).as_posix() not in replaced]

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
    replaced = {os.path.realpath(vault / old): os.path.realpath(vault / new)
                for old, new in replaced_captures(vault).items()}
    if not successors and not replaced:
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
            if target in replaced:  # A remaining legacy citation: its own twin is current.
                findings.append((p.relative_to(vault).as_posix(), os.path.relpath(target, vault),
                                 os.path.relpath(replaced[target], vault)))
                continue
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
            != render_index(vault, directory, catalog)] + [
        directory / "index.md" for directory in replaced_only_indexes(vault, catalog)
        if (directory / "index.md").read_text(encoding="utf-8", errors="replace")
        != render_index(vault, directory, {**catalog, directory: []})]

def trigram_drift(con: sqlite3.Connection) -> bool:
    """The optional fallback must match public passages by rowid, not just by count."""
    if not con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='passages_trigram'").fetchone():
        return False
    try:
        return con.execute(
            "SELECT 1 FROM passages p LEFT JOIN passages_trigram t ON t.rowid = p.rowid "
            "WHERE p.path NOT GLOB 'personal/*' AND (t.rowid IS NULL OR t.heading IS NOT p.heading "
            "OR t.body IS NOT p.body OR t.aliases IS NOT p.aliases) LIMIT 1"
        ).fetchone() is not None
    except sqlite3.OperationalError as exc:
        # A checkout created with a newer SQLite still supports exact searches.
        if "no such tokenizer: trigram" in str(exc):
            return False
        raise


def fts_drift(vault: Path, public_rows: list[dict] | None = None) -> bool:
    db = db_path(vault)
    if not db.is_file():
        return True
    columns = FTS_COLUMNS
    # doctor reads the atomically replaced index without creating a journal, WAL or lock.
    public = public_rows is not None
    try:
        con = sqlite3.connect(db.as_uri() + "?mode=ro&immutable=1", uri=True) if public else sqlite3.connect(db)
        try:
            if fts_layout(con) != FTS_COLUMNS or passage_layout(con) != PASSAGE_COLUMNS:
                return True  # An older layout, e.g. without passages, needs a rebuild.
            indexed = {row[0]: row[1:] for row in con.execute(
                "SELECT * FROM notes WHERE ? OR path NOT GLOB 'personal/*'", (not public,)
            )}
            if public_rows is not None:
                rows = sorted(public_rows, key=lambda row: Path(row["path"]))
                passages = con.execute("SELECT * FROM passages WHERE path NOT GLOB 'personal/*' ORDER BY rowid")
                if list(passages) != passage_rows(vault, rows) or trigram_drift(con):
                    return True
        finally:
            con.close()
    except sqlite3.DatabaseError:
        return True
    notes = public_rows if public_rows is not None else index_rows(vault)
    return indexed != {note["path"]: tuple(note[c] for c in columns[1:]) for note in notes}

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

# Local, user-bound locations that must not reach a shared bundle (spec 0006 C1).
LOCAL_PATH_RE = re.compile(r"^(?:file:|~[/\\]|[A-Za-z]:[\\/]|\\\\|/(?:Users|home|root|tmp|var|private|mnt|"
                           r"Volumes|media|opt|srv)/)", re.I)
FILE_URI_RE = re.compile(r"\bfile:/", re.I)  # A file: URI anywhere in staged text: log, history, autolinks.
# Links and images, an empty image label included: `![](/Users/x/p.png)` is still a reference.
ANY_LINK_RE = re.compile(LINK_RE.pattern.replace("(?<!!)", "", 1).replace("]])+)", "]])*)", 1))
assert ANY_LINK_RE.pattern != LINK_RE.pattern.replace("(?<!!)", "", 1), "empty-label replacement must apply"
SHARE_BLOCKERS = {
    "database": "tracked local database, lock or temporary index file",
    "personal": "tracked personal/ file",
    "symlink": "tracked symlink",
    "local": "reference to a local file:// or user path",
    "outside": "link leaves the bundle",
    "missing": "link target is not in the publication candidate (Git index)",
    "original": "declared repo: original is missing from the Git index or is not a regular file",
    "original-private": "declared repo: original is a database, lock or personal file",
    "original-link": "the Original section's first link is not exactly the declared repo: original",
}
SHARE_HINTS = {
    "archive": "archive or history file; share only after an explicit decision",
    "stale": "expired stale_after; recheck before sharing",
}

def git(cwd: Path, *args: str, stdin: bytes | None = None) -> bytes:
    """Run a read-only git command; failures become a ValueError without the command output."""
    try:
        result = subprocess.run(["git", "-C", str(cwd), *args], input=stdin, capture_output=True)
    except FileNotFoundError:
        raise ValueError("git is not installed; lint --share reads the Git index") from None
    if result.returncode:
        raise ValueError(f"git {args[0]} failed; lint --share needs the bundle inside a Git repository")
    return result.stdout

def git_blobs(top: Path, shas: list[str]) -> dict[str, bytes]:
    """Contents of the given blob IDs, read from the object store, never the working tree."""
    out = git(top, "cat-file", "--batch", stdin="".join(f"{sha}\n" for sha in shas).encode())
    blobs, pos = {}, 0
    while pos < len(out):
        header_end = out.index(b"\n", pos)
        sha, _, size = out[pos:header_end].decode().split(" ")
        start = header_end + 1
        blobs[sha] = out[start:start + int(size)]
        pos = start + int(size) + 1
    return blobs

def local_reference(value: str) -> bool:
    return bool(LOCAL_PATH_RE.match(value.strip().strip("<>")))

def forbidden_name(name: str) -> bool:
    """A local database, lock or temporary index file by its name."""
    return (name in (".sb.lock", "index.db") or name.startswith(("index.db-", ".index.db."))
            or name.endswith((".db", ".sqlite", ".sqlite3")))

def share_findings(vault: Path, project_root: Path | None = None) -> tuple[list, list, int]:
    """(blockers, hints, tracked file count) of the bundle's publication candidate (spec 0006 C1).

    Reads only the Git index: tracked paths and staged contents, never working-tree files and
    never personal/ contents. Findings are (bundle-relative path, category); no found value is
    returned. Raises ValueError without git, outside a repository or with unresolved conflicts.
    """
    vault = vault.resolve()
    top = Path(git(vault, "rev-parse", "--show-toplevel").decode().strip()).resolve()
    prefix = vault.relative_to(top).as_posix() if vault != top else ""
    entries: dict[str, tuple[str, str]] = {}
    for record in git(top, "ls-files", "--cached", "--stage", "-z").split(b"\0"):
        if not record:
            continue
        meta, _, path = record.decode("utf-8", errors="surrogateescape").partition("\t")
        mode, sha, stage = meta.split(" ")
        if stage != "0":
            raise ValueError("the Git index has unresolved merge conflicts; resolve them first")
        entries[path] = (mode, sha)
    root = (project_root.expanduser() if project_root else vault.parent).resolve()
    root_rel = os.path.relpath(root, top).replace(os.sep, "/")
    root_rel = None if root_rel.startswith("..") else ("" if root_rel == "." else root_rel)
    start = f"{prefix}/" if prefix else ""
    bundle = {path[len(start):]: entry for path, entry in entries.items() if path.startswith(start)}
    if "index.md" not in bundle and "schema.md" not in bundle:
        raise ValueError("the Git index holds no second-brain bundle here; stage its index.md or schema.md")
    blockers: set[tuple[str, str]] = set()
    hints: set[tuple[str, str]] = set()
    readable, archive_texts = [], []
    for rel, (mode, sha) in bundle.items():
        parts, name = rel.split("/"), rel.rsplit("/", 1)[-1]
        if parts[0] == "personal":
            blockers.add((rel, "personal"))  # First: the path alone blocks, and its name is withheld.
        elif forbidden_name(name):
            blockers.add((rel, "database"))
        elif mode == "120000":
            blockers.add((rel, "symlink"))
        elif parts[0] in ("_raw", "raw", ".history"):
            hints.add((rel, "archive"))
            if name.endswith((".md", ".txt")):
                archive_texts.append((rel, sha))  # Prior page bytes can still hold a local path.
        elif name.endswith(".md"):
            readable.append((rel, sha))
    shas = [sha for _, sha in readable + archive_texts]
    blobs = git_blobs(top, shas) if shas else {}
    for rel, sha in archive_texts:
        if FILE_URI_RE.search(blobs[sha].decode("utf-8", errors="replace")):
            blockers.add((rel, "local"))

    def local_value(value: str) -> bool:
        """A local reference, or an absolute path that is not an OKF bundle-root path in the index."""
        value = value.strip().strip("<>")
        if local_reference(value):
            return True
        return value.startswith("/") and not value.startswith("//") and f"{start}{value.lstrip('/')}" not in entries

    now = dt.datetime.now(dt.timezone.utc)
    for rel, sha in readable:
        text = blobs[sha].decode("utf-8", errors="replace")
        front = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
        meta = front.group(1) if front else ""
        fields = _frontmatter_fields(meta.splitlines())
        values = re.findall(r'"((?:[^"\\]|\\.)*)"|\'([^\']*)\'|:[ \t]+([^\s,{}\[\]"\']+)', meta)
        if FILE_URI_RE.search(text) or any(local_value(v) for group in values for v in group if v):
            blockers.add((rel, "local"))
        stale = parse_instant(fields.get("stale_after", "")) if fields.get("stale_after") else None
        if stale and now >= stale:
            hints.add((rel, "stale"))
        body = text[front.end():] if front else text
        capture = (rel.split("/")[0] == "sources" and not rel.endswith("index.md")) or fields.get("type") == "source"
        # A capture quotes its source; only the links `capture` generated after it count.
        linked = body[len(strip_capture_tail(body)):] if capture else body
        tail_lines = linked.strip().split("\n")
        original_bullets = []  # The bullets of the generated `## Original` section, in order.
        if capture and tail_lines[:2] == ["## Original", ""]:
            for line in tail_lines[2:]:
                if not line.startswith("- "):
                    break
                original_bullets.append(line)
        address = fields.get("source_address", "")
        expected = None
        if capture and fields.get("source_id") and address.startswith("repo:"):
            # The declared original is part of the candidate: it must be a tracked regular file.
            expected = posixpath.join(root_rel, address[5:]) if root_rel is not None else None
            if expected is None or entries.get(expected, ("",))[0] not in ("100644", "100755"):
                blockers.add((rel, "original"))
            elif forbidden_name(posixpath.basename(expected)) or expected.startswith(f"{start}personal/"):
                blockers.add((rel, "original-private"))
            # The first Original bullet `capture` writes holds the one link to that file; a second one,
            # the preserved copy in _raw/ (--archive-original), is checked like any other link below.
            first = ANY_LINK_RE.findall(original_bullets[0]) if original_bullets else []
            raw_target = first[0][1].strip("<>") if len(first) == 1 else ""
            # A literal `#` or `?` would make Markdown read a fragment or query: never the exact file.
            target = urllib.parse.unquote(raw_target) if raw_target and not re.search(r"[#?]", raw_target) else ""
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(f"{start}{rel}"), target)) if target else ""
            if resolved != expected or len(original_bullets) > 2:
                blockers.add((rel, "original-link"))
            linked = linked.replace(original_bullets[0], "", 1) if original_bullets else linked
        for line in markdown_outside_code(linked).splitlines():
            for match in ANY_LINK_RE.finditer(line):
                target = match.group("destination").strip("<>")
                if local_reference(target):
                    blockers.add((rel, "local"))
                    continue
                if target.lower().startswith("repo:"):
                    blockers.add((rel, "outside"))  # Only the generated relative original link may leave.
                    continue
                if target.startswith("#") or EXTERNAL_SCHEME_RE.match(target):
                    continue
                path = urllib.parse.unquote(target.split("#", 1)[0].split("?", 1)[0])
                base = posixpath.dirname(f"{start}{rel}")
                joined = posixpath.normpath(f"{start}{path.lstrip('/')}" if path.startswith("/")
                                            else posixpath.join(base, path))
                joined = "" if joined == "." else joined
                inside = (joined == prefix or joined.startswith(start)) if start else not joined.startswith("..")
                if inside:
                    if joined not in entries and posixpath.join(joined, "index.md") not in entries:
                        blockers.add((rel, "missing"))
                    continue
                blockers.add((rel, "outside"))  # The generated original bullet was checked and removed above.
    return sorted(blockers), sorted(hints), len(bundle)

def cmd_share(vault: Path, project_root: str | None) -> int:
    """lint --share: block a publication candidate that would expose local or private material."""
    try:
        blockers, hints, count = share_findings(vault, Path(project_root) if project_root else None)
    except ValueError as exc:
        sys.exit(f"[sb] lint --share: {exc}")
    print(f"[sb] lint --share: {len(blockers)} blocker(s), {len(hints)} hint(s) in {count} tracked bundle "
          "file(s); checked the Git index, not the working tree")
    private = sum(kind == "personal" for _, kind in blockers)
    if private:  # Even a personal file name may be private; report the count only.
        print(f"    blocker: personal/ — {private} {SHARE_BLOCKERS['personal']}(s); names withheld")
    for rel, kind in blockers:
        if kind != "personal":
            print(f"    blocker: {rel} — {SHARE_BLOCKERS[kind]}")
    for rel, kind in hints:
        print(f"    hint: {rel} — {SHARE_HINTS[kind]}")
    print("[sb] not checked: Git history, secrets in text, source rights; a human owner reviews before merge")
    return 1 if blockers else 0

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
