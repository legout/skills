"""Markdown catalog and FTS5 indexing, search, and evaluation."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import shlex
import sqlite3
import sys
import tempfile
import urllib.parse
from pathlib import Path
from .common import (
    INDEX_END,
    FTS_COLUMNS,
    INDEX_START,
    PASSAGE_COLUMNS,
    TRIGRAM_DDL,
    has_trigram,
    passage_layout,
    passage_rows,
    actor_kinds,
    fts_layout,
    PAGE_FOLDERS,
    _mask_fenced_code,
    atomic_write_text,
    connect,
    db_path,
    is_personal,
    markdown_link,
    note_files,
    parse_instant,
    parse_note,
    replaced_captures,
)

PASSAGE_INSERT = ("INSERT INTO passages(rowid, path, anchor, kind, status, heading, body, aliases) "
                  "VALUES(?, ?, ?, ?, ?, ?, ?, ?)")
TRIGRAM_INSERT = "INSERT INTO passages_trigram(rowid, heading, body, aliases) VALUES(?, ?, ?, ?)"
# Bound parameters only; the statements below are complete literals.
PASSAGE_SEARCH = (
    "SELECT p.rowid, p.path, p.anchor, p.kind, p.heading, snippet(passages, 5, '>>', '<<', '…', 16)"
    " FROM passages p WHERE passages MATCH ? AND (? OR p.status NOT IN ('deprecated', 'replaced'))"
    " AND (? OR p.path NOT LIKE 'personal/%') ORDER BY rank")
PASSAGE_EXISTS = (
    "SELECT 1 FROM passages p WHERE passages MATCH ? AND (? OR p.status NOT IN ('deprecated', 'replaced'))"
    " AND (? OR p.path NOT LIKE 'personal/%') LIMIT 1")
TRIGRAM_SEARCH = (
    "SELECT p.rowid, p.path, p.anchor, p.kind, p.heading, snippet(passages_trigram, 1, '>>', '<<', '…', 16)"
    " FROM passages_trigram JOIN passages p ON p.rowid = passages_trigram.rowid"
    " WHERE passages_trigram MATCH ? AND (? OR p.status NOT IN ('deprecated', 'replaced'))"
    " AND (? OR p.path NOT LIKE 'personal/%') ORDER BY passages_trigram.rank")

def index_catalog(vault: Path, files: list[Path] | None = None) -> dict[Path, list[dict]]:
    """Group knowledge notes by the directory whose generated index lists them.

    personal/ is owner territory: its notes are searchable on request but get no
    generated navigation, so the CLI never writes there.
    """
    catalog = {vault: [], **{vault / name: [] for name in ("notes", "sources", *PAGE_FOLDERS.values())}}
    # A legacy capture a repair replaced leaves navigation, and so may its whole day folder.
    replaced = replaced_captures(vault)
    for note in files if files is not None else note_files(vault):
        if is_personal(vault, note) or note.relative_to(vault).as_posix() in replaced:
            continue
        catalog.setdefault(note.parent, []).append(parse_note(note, vault))
        directory = note.parent
        while directory != vault:
            directory = directory.parent
            catalog.setdefault(directory, [])
    return dict(sorted(catalog.items(), key=lambda item:
                       (len(item[0].relative_to(vault).parts), item[0].as_posix())))

def replaced_only_indexes(vault: Path, catalog: dict[Path, list[dict]]) -> list[Path]:
    """Folders that left navigation because a repair replaced all their captures but still have a
    generated index. A rebuild empties its generated block and keeps its human text; no parent
    links it, and a team checkout without the private record has none of them."""
    folders = {(vault / rel).parent for rel in replaced_captures(vault)}
    return sorted(d for d in folders if d not in catalog and (d / "index.md").is_file()
                  and not (d / "index.md").is_symlink())

def index_rows(vault: Path, files: list[Path] | None = None) -> list[dict]:
    """Every searchable note, personal ones included; search filters them by default.

    A legacy capture a repair replaced stays searchable with status `replaced`, so default
    searches hide it like a deprecated note and `--all` shows it."""
    replaced = replaced_captures(vault)
    rows = [parse_note(note, vault) for note in (note_files(vault) if files is None else files)]
    for row in rows:
        if row["path"] in replaced:
            row["status"] = "replaced"
    return rows

def fts_query(query: str, raw: bool) -> str:
    """Plain terms become quoted phrases joined by OR, so punctuation never breaks a search."""
    if raw:
        return query
    terms = [term for term in query.split() if re.search(r"\w", term)]
    return " OR ".join('"' + term.replace('"', '""') + '"' for term in terms) or '""'

def index_block(vault: Path, directory: Path, catalog: dict[Path, list[dict]]) -> str:
    index = directory / "index.md"
    notes = catalog[directory]
    children = [path for path in catalog if path.parent == directory]
    lines = [INDEX_START, "## Documents", ""]
    special = [f"- {markdown_link(index, vault / 'schema.md', 'Wiki schema')}"] if directory == vault else []
    if notes or special:
        lines.extend(special)
        for meta in notes:
            kind = f" — `{meta['type']}`" if meta["type"] else ""
            lines.append(f"- {markdown_link(index, vault / meta['path'], meta['title'])}{kind}")
    else:
        lines.append("_No documents yet._")
    lines.extend(("", "## Folders", ""))
    if children:
        for child in children:
            lines.append(f"- {markdown_link(index, child / 'index.md', child.name + '/')}")
    else:
        lines.append("_No subfolders._")
    lines.append(INDEX_END)
    return "\n".join(lines)

def render_index(vault: Path, directory: Path, catalog: dict[Path, list[dict]]) -> str:
    path = directory / "index.md"
    title = f"{vault.name} — Knowledge Index" if directory == vault else f"{directory.name} — Index"
    existing = path.read_text(encoding="utf-8", errors="replace") if path.exists() else f"# {title}\n"
    existing = existing.replace("\r\n", "\n").replace("\r", "\n")
    block = index_block(vault, directory, catalog)
    lines = existing.splitlines(keepends=True)
    visible, _ = _mask_fenced_code(existing)
    ranges = []
    start = None
    for i, line in enumerate(visible):
        marker = line.strip()
        if marker == INDEX_START and start is None:
            start = i
        elif marker == INDEX_END and start is not None:
            ranges.append((start, i))
            start = None
    if len(ranges) == 1:
        start, end = ranges[0]
        return "".join(lines[:start]) + block + "\n" + "".join(lines[end + 1:])
    remove = {i for first, last in ranges for i in range(first, last + 1)}
    remove.update(i for i, line in enumerate(visible) if line.strip() in {INDEX_START, INDEX_END})
    existing = "".join(line for i, line in enumerate(lines) if i not in remove)
    return existing.rstrip() + "\n\n" + block + "\n"

def cmd_index(vault: Path) -> int:
    vault = vault.resolve()
    catalog = index_catalog(vault)
    rows = sorted(index_rows(vault), key=lambda row: Path(row["path"]))
    untyped = [r["path"] for r in rows if not r["type"] and not r["path"].startswith("personal/")]
    indexes = [(directory / "index.md", render_index(vault, directory, catalog))
               for directory in catalog]
    # Rendered with an empty entry of its own, so the parents' folder lists stay without it.
    indexes += [(directory / "index.md", render_index(vault, directory, {**catalog, directory: []}))
                for directory in replaced_only_indexes(vault, catalog)]
    for path, text in indexes:
        if not path.exists() or path.read_text(encoding="utf-8", errors="replace") != text:
            atomic_write_text(path, text)

    fd, temp_name = tempfile.mkstemp(prefix=".index.db.", suffix=".tmp", dir=vault)
    os.close(fd)
    temp_db = Path(temp_name)
    try:
        con = connect(vault, temp_db)
        try:
            trigram = has_trigram(con)
            with con:
                for row in rows:
                    con.execute(
                        f"INSERT INTO notes({', '.join(FTS_COLUMNS)}) VALUES({', '.join('?' * len(FTS_COLUMNS))})",
                        tuple(row[key] for key in FTS_COLUMNS),
                    )
                if trigram:
                    con.execute(TRIGRAM_DDL)
                for rowid, passage in enumerate(passage_rows(vault, rows), 1):
                    con.execute(PASSAGE_INSERT, (rowid, *passage))
                    if trigram:  # Same rowid, so a fallback hit maps back to its passage.
                        con.execute(TRIGRAM_INSERT, (rowid, *passage[-3:]))  # heading, body, aliases
        finally:
            con.close()
        os.replace(temp_db, db_path(vault))
    finally:
        temp_db.unlink(missing_ok=True)
    print(f"[sb] indexed {len(rows)} Markdown files in {len(indexes)} directory indexes + FTS")
    print(f"[sb] FTS: {db_path(vault)}")
    if untyped:
        print(f"[sb] OKF WARNING: {len(untyped)} file(s) without 'type' (required by OKF):")
        for p in untyped[:10]:
            print(f"    {p}")
    return 0

def ranked_rows(con: sqlite3.Connection, query: str, limit: int, show_all: bool,
                personal: bool = False) -> list[tuple]:
    # One ranking/filter path for interactive search and evaluation; all values are bound.
    return con.execute(
        "SELECT path, title, type, tags, status, stale_after, verified,"
        " snippet(notes, 7, '>>', '<<', '…', 12)"
        " FROM notes WHERE notes MATCH ? AND (? OR status NOT IN ('deprecated', 'replaced'))"
        " AND (? OR path NOT LIKE 'personal/%') ORDER BY rank LIMIT ?",
        (query, show_all, personal, limit),
    ).fetchall()

def grep_hint(vault: Path, query: str) -> str:
    # Literal match (-F); rg matches globs against root-prefixed paths, hence the leading **/.
    return f"rg -i -F --glob '!**/personal/**' -- {shlex.quote(query)} {shlex.quote(str(vault))}"

def search_error(exc: sqlite3.OperationalError, vault: Path, raw: bool) -> str:
    if "no such table" in str(exc) or "no such column" in str(exc) and not raw:
        return f"[sb] index.db has an outdated layout ({exc}); an authorized `index` run rebuilds it"
    if raw:
        return f"[sb] FTS5 query error ({exc}); drop --fts to search plain terms"
    return f"[sb] search error ({exc})"

def index_layout_current(con: sqlite3.Connection) -> bool:
    """Both FTS tables have the layout this CLI writes; anything else needs an `index` run."""
    return fts_layout(con) == FTS_COLUMNS and passage_layout(con) == PASSAGE_COLUMNS

def exact_terms(query: str) -> list[str]:
    """Codes and identifiers in a plain query: words with a digit, `_` or inner punctuation.
    FTS5 splits `102_IN_38` and `102-IN-38` alike, so these must also occur literally."""
    return [term.strip(".,;:!?()[]\"'") for term in query.split()
            if not term.isalpha() and re.search(r"\w", term) and re.search(r"[\d_]|\w[^\w\s]+\w", term)]

def literal_match(text: str, term: str) -> bool:
    """The identifier occurs in the text as a whole token, ignoring case: no word character,
    `-`, `.` or `/` directly around it, so `E0257` matches neither `E0257.1` nor `X/E0257`.
    A sentence-ending period after the identifier is still a boundary."""
    return bool(re.search(rf"(?<![\w./-]){re.escape(term)}(?![\w/-]|\.\w)", text, re.I))

def fallback_terms(query: str) -> list[str]:
    """Plain words eligible for the partial-word fallback: letters only, at least four.
    Codes and identifiers (any digit, underscore or punctuation) always stay exact."""
    return list(dict.fromkeys(term for term in query.split() if term.isalpha() and len(term) >= 4))

def passage_hits(con: sqlite3.Connection, query: str, show_all: bool, personal: bool,
                 raw: bool) -> tuple[list[tuple], bool]:
    """(rows, fallback_unavailable), unlimited. Rows: (rowid, path, anchor, kind, heading, snippet, partial).

    Terms match independently, as in page search. Regular matches come first, ranked as FTS5
    ranks them; an identifier counts for a passage only where it occurs literally in its
    heading, text or aliases, and those passages precede ones matched only by a plain word. Every plain word without a regular match under the same filters
    is then looked up as a partial word in the trigram table; those passages follow.
    Duplicates are removed by rowid.
    """
    filters = (show_all, personal)
    rows = [(*row, False) for row in con.execute(PASSAGE_SEARCH, (fts_query(query, raw), *filters))]
    codes = [] if raw else exact_terms(query)
    if codes:
        words = [term for term in query.split() if term.strip(".,;:!?()[]\"'") not in codes]
        texts = dict(con.execute("SELECT rowid, heading || char(10) || body || char(10) || aliases "
                                 "FROM passages").fetchall())
        by_word = {row[0]: (*row, False) for row in con.execute(
            PASSAGE_SEARCH, (fts_query(" ".join(words), False), *filters))} if words else {}
        # FTS5 reads `102-IN-38` and `102_IN_38` as one token, so its rank and snippet may favour the
        # wrong spelling. Passages where an identifier occurs literally come first, in FTS order; then
        # passages matched only by a plain word, ranked and highlighted by the plain words alone.
        literal = [row for row in rows if any(literal_match(texts.get(row[0], ""), code) for code in codes)]
        taken = {row[0] for row in literal}
        rows = literal + [row for rowid, row in by_word.items() if rowid not in taken]
    seen = {row[0] for row in rows}
    missing = [] if raw else [term for term in fallback_terms(query) if not con.execute(
        PASSAGE_EXISTS, (fts_query(term, False), *filters)).fetchone()]
    has_table = bool(con.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'passages_trigram'").fetchone())
    usable = has_table
    if missing and has_table:
        try:
            for term in missing:
                for row in con.execute(TRIGRAM_SEARCH, ('"' + term.replace('"', '""') + '"', *filters)):
                    if row[0] not in seen:
                        rows.append((*row, True))
                        seen.add(row[0])
        except sqlite3.OperationalError:
            usable = False  # A trigram index read by an SQLite without that tokenizer: stay exact.
    return rows, bool(missing) and not usable

def cmd_search_passages(vault: Path, con: sqlite3.Connection, query: str, limit: int,
                        show_all: bool, raw: bool, personal: bool) -> int:
    """Print the matching heading sections with path#anchor, origin and review state (spec 0006 B2)."""
    db = db_path(vault)
    try:
        rows, unavailable = passage_hits(con, query, show_all, personal, raw)
    except sqlite3.OperationalError as exc:
        con.close()
        sys.exit(search_error(exc, vault, raw))
    states = {path: (status, stale_after, verified) for path, status, stale_after, verified in con.execute(
        "SELECT path, status, stale_after, verified FROM notes")}
    con.close()
    if unavailable:
        print("[sb] partial-word fallback unavailable: this SQLite or index has no FTS5 trigram; "
              "showing exact word matches only")
    now = dt.datetime.now(dt.timezone.utc)
    gone = sorted({path for _, path, *_ in rows if not (vault / path).is_file()})
    rows = [row for row in rows if row[1] not in gone][:limit]  # Limit after dropping missing files.
    if gone:  # A checkout or rename removed them; they are no longer evidence.
        print(f"[sb] {len(gone)} indexed file(s) no longer exist and are not shown "
              f"({', '.join(gone[:3])}{', …' if len(gone) > 3 else ''}); an authorized `index` run refreshes the index")
    for _, path, anchor, kind, heading, snip, partial in rows:
        status, stale_after, verified = states.get(path, ("", "", ""))
        instant = parse_instant(stale_after) if stale_after else None
        trust = "human-verified" if "human" in actor_kinds(verified) else "machine-verified" if verified else ""
        marks = [kind, trust, status if status not in ("", "stable") else "",
                 "STALE" if instant and now >= instant else "",
                 "newer than index" if (vault / path).stat().st_mtime_ns > db.stat().st_mtime_ns else "",
                 "partial word" if partial else ""]
        where = f"{path}#{anchor}" if anchor else f"{path}  (no unique anchor; not citable)"
        print(f"{vault / where}\n    {heading or '(text before the first heading)'}  "
              f"[{' '.join(m for m in marks if m)}]\n    …{snip}…")
    if not rows:
        print(f"[sb] No passages match {query!r}.")
        print(f"[sb] Exact-text fallback: {grep_hint(vault, query)}")
        return 1
    return 0

def cmd_search(vault: Path, query: str, limit: int, show_all: bool,
               raw: bool = False, personal: bool = False, passages: bool = False) -> int:
    if limit < 1:
        sys.exit("[sb] --limit must be at least 1")
    db = db_path(vault)
    if not db.exists():
        print(f"[sb] No search index yet; an authorized `index` run creates it. Meanwhile: {grep_hint(vault, query)}")
        return 1
    con = sqlite3.connect(db)
    if not index_layout_current(con):
        con.close()
        sys.exit("[sb] index.db has an older layout; an authorized `index` run rebuilds it. "
                 f"Meanwhile: {grep_hint(vault, query)}")
    if passages:
        return cmd_search_passages(vault, con, query, limit, show_all, raw, personal)
    match = fts_query(query, raw)
    try:
        rows = ranked_rows(con, match, limit, show_all, personal)
    except sqlite3.OperationalError as exc:
        con.close()
        sys.exit(search_error(exc, vault, raw))
    now = dt.datetime.now(dt.timezone.utc)
    for path, title, ntype, tags, status, stale_after, verified, snip in rows:
        stale = ""
        if stale_after:
            inst = parse_instant(stale_after)
            if inst and now >= inst:
                stale = " [STALE]"
        # OKF §5.3: the tier keys off the actor kind, not a substring anywhere in the entry.
        trust = "human-verified" if "human" in actor_kinds(verified) else "machine-verified" if verified else ""
        meta = " ".join(x for x in (ntype, trust, status if status != "stable" else "", tags) if x)
        print(f"{vault / path}\n    {title}  [{meta}]{stale}\n    …{snip}…")
    if not rows:
        extra = ""
        if not show_all:
            hidden = con.execute(
                "SELECT count(*) FROM notes WHERE notes MATCH ? AND status IN ('deprecated', 'replaced')"
                " AND (? OR path NOT LIKE 'personal/%')", (match, personal),
            ).fetchone()[0]
            if hidden:
                extra = f" ({hidden} deprecated entries hidden; use --all to show them)"  # Replaced captures count too.
        con.close()
        print(f"[sb] No matches for {query!r}.{extra}")
        newer = [p for p in note_files(vault) if p.stat().st_mtime_ns > db.stat().st_mtime_ns]
        if newer:
            print(f"[sb] index.db is older than {len(newer)} Markdown file(s); an authorized "
                  "`index` run refreshes it.")
        print(f"[sb] Exact-text fallback: {grep_hint(vault, query)}")
        return 1
    con.close()
    return 0

def cmd_eval(vault: Path, cases_file: Path) -> int:
    """Evaluate the current non-deprecated FTS ranking without modifying the vault."""
    cases = []
    try:
        lines = cases_file.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        sys.exit(f"[sb] eval: cannot read cases: {exc}")
    for line_no, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as exc:
            sys.exit(f"[sb] eval line {line_no}: invalid JSON: {exc}")
        if not isinstance(case, dict) or not isinstance(case.get("q"), str) or not case["q"].strip():
            sys.exit(f"[sb] eval line {line_no}: expected nonempty q string")
        gold = case.get("gold")
        if (not isinstance(gold, list) or not gold or any(
                not isinstance(p, str) or not p.endswith(".md") or Path(p).is_absolute()
                or ".." in Path(p).parts or Path(p).as_posix() != p for p in gold)):
            sys.exit(f"[sb] eval line {line_no}: gold must be nonempty vault-relative Markdown paths")
        cases.append((line_no, case["q"], set(gold)))
    if not cases:
        sys.exit("[sb] eval: no cases")
    db = db_path(vault)
    if not db.exists():
        sys.exit("[sb] eval: no search index yet; an authorized `index` run creates it")
    ranks = []
    try:
        con = sqlite3.connect(f"file:{urllib.parse.quote(str(db.resolve()))}?mode=ro", uri=True)
        try:
            if not index_layout_current(con):
                sys.exit("[sb] eval: index.db has an older layout; an authorized `index` run rebuilds it")
            for line_no, query, gold in cases:
                try:
                    paths = [row[0] for row in ranked_rows(con, fts_query(query, False), 10, False)]
                except sqlite3.OperationalError as exc:
                    sys.exit(f"[sb] eval line {line_no}: search error: {exc}")
                ranks.append(next((i for i, path in enumerate(paths, 1) if path in gold), None))
        finally:
            con.close()
    except sqlite3.Error as exc:
        sys.exit(f"[sb] eval: cannot read index: {exc}")
    for i, (line_no, query, _) in enumerate(cases):
        rank = ranks[i]
        print(f"[sb] eval line {line_no}: {'rank=' + str(rank) if rank else 'MISS'} q={json.dumps(query, ensure_ascii=False)}")
    score = " ".join(f"hit@{k}={sum(rank is not None and rank <= k for rank in ranks) / len(ranks):.1%}"
                     for k in (1, 3, 5, 10))
    mrr = sum(1 / rank for rank in ranks if rank is not None) / len(ranks)
    print(f"[sb] eval: {len(ranks)} cases, {score} MRR@10={mrr:.3f}")
    return 0
