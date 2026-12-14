"""Bundle initialization and knowledge write operations."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
import urllib.parse
from pathlib import Path

from .common import (
    ACTOR,
    FRONTMATTER_FIELD,
    HOOK_BLOCK,
    LANGUAGE_RE,
    PAGE_FOLDERS,
    RESERVED,
    VALID_STATUS,
    WIKILINK_RE,
    _capture_fields,
    atomic_write_bytes,
    atomic_write_text,
    bundle_path,
    create_bundle,
    dated_path,
    db_path,
    deprecate,
    file_sha256,
    format_markdown_body,
    is_bundle,
    markdown_link,
    markdown_outside_code,
    md_links,
    now_utc,
    parse_instant,
    parse_note,
    portable_source,
    preserved_original,
    project_origins,
    resolve_link,
    slugify,
    source_link,
    strip_flow_comment,
    write_log,
)
from .index import (
    cmd_index,
)
from .maintenance import (
    citation_problems,
    citation_set,
    uncited_captures,
)

PREVIOUS_TAIL_RE = re.compile(r"\n## Previous capture\n\n- \[(?:\\.|[^\]\\])*\]\(([^)]+)\)\n*\Z")


def mutable_note(vault: Path, rel: str, *, allow_source: bool = False) -> Path:
    target = bundle_path(vault, rel)
    if (not target.is_relative_to(vault) or not target.is_file()
            or target.name in RESERVED or target.suffix.lower() != ".md"):
        sys.exit(f"[sb] not a regular Markdown concept in the bundle: {rel}")
    folder = top_folder(vault, target)
    if (folder in ("personal", "_raw", "raw", ".history")
            or not allow_source and (folder == "sources" or _capture_fields(target).get("type") == "source")):
        sys.exit(f"[sb] cannot modify protected original: {rel}")
    return target

def top_folder(vault: Path, target: Path) -> str:
    # Case-insensitive file systems (APFS, NTFS) accept CONCEPTS/x.md for concepts/x.md.
    return target.relative_to(vault).parts[0].casefold()

def check_citations(vault: Path, src: Path, body: str) -> None:
    """Raise ValueError for a missing or ambiguous evidence anchor or an invalid `## Relations` entry."""
    # graph imports maintenance; import late, once needed.
    from .graph import relation_problems

    problems = citation_problems(vault, src, body)
    if problems:
        raise ValueError("invalid evidence anchor: " + "; ".join(problems))
    problems = relation_problems(vault, src, body)
    if problems:
        raise ValueError("invalid relation: " + "; ".join(problems))

def reject_wikilinks(body: str) -> None:
    found = WIKILINK_RE.findall(markdown_outside_code(body))
    if found:
        sys.exit(f"[sb] use standard Markdown links [text](path.md), not wikilinks: [[{found[0]}]]")

def read_body(body_file: str) -> str:
    """Read --body-file ('-' = stdin) as UTF-8 text with its line endings intact."""
    try:
        data = sys.stdin.buffer.read() if body_file == "-" else Path(body_file).expanduser().read_bytes()
        return data.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        sys.exit(f"[sb] cannot read --body-file {body_file}: {exc}")

def supplied_body(args: argparse.Namespace) -> str:
    """The --body-file text sb.py read before locking, else read it now."""
    text = getattr(args, "body_text", None)
    return read_body(args.body_file) if text is None else text

def related_target(vault: Path, raw: str, *, exclude: Path | None = None) -> Path:
    """Resolve one --related path to a different Markdown note inside the bundle."""
    target = bundle_path(vault, raw)
    if (not target.is_relative_to(vault) or not target.is_file() or target == exclude
            or target.name in RESERVED or target.suffix.lower() != ".md"):
        sys.exit(f"[sb] --related must point to a different Markdown note inside the bundle: {raw}")
    return target

def create_exclusive(vault: Path, folder: str, title: str, text: str) -> Path:
    """Write a new dated file without ever replacing one a parallel writer created."""
    while True:
        path = dated_path(vault, folder, title, dt.date.today().isoformat())
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with path.open("x", encoding="utf-8", newline="") as stream:
                stream.write(text)
            return path
        except FileExistsError:
            continue

def source_resource_lines(lines: list[str]) -> list[int]:
    """Indexes of the `- { resource: ... }` items directly in the top-level `sources:` list.

    Lines inside another field (an owner's literal block, say) only look like resources."""
    found, inside = [], False
    for i, line in enumerate(lines):
        if re.match(r"^\s*#", line):
            continue  # A comment line, even unindented, neither starts nor ends a field.
        if re.match(r"^\S", line):
            inside = re.match(r"^sources:[ \t]*(?:#.*)?$", line) is not None
        elif inside and re.match(r"^\s+- \{ resource: \"(?:[^\"\\]|\\.)*\"", line):
            found.append(i)
    return found

def evidence_set(text: str) -> tuple[set[str], set[str]]:
    """Read the related paths and source URIs a CLI-written page records.

    The CLI appends `## Related` and `## Sources` last, so only the final Related
    list counts; source URIs come from the frontmatter, never from the body.
    """
    header = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    lists = re.findall(r"^## Related\n\n((?:- .*\n?)+)", text, re.M)
    lines = (header.group(1) if header else "").split("\n")
    sources = {m.group(1) for i in source_resource_lines(lines)
               if (m := re.match(r"^\s+- \{ resource: (\"(?:[^\"\\]|\\.)*\")", lines[i]))}
    paths = set(re.findall(r"\]\(([^)]+)\)", lists[-1])) if lists else set()
    uris = set()
    for uri in sources:
        try:
            uris.add(json.loads(uri))
        except json.JSONDecodeError:
            uris.add(uri.strip('"'))  # Owner-edited escape; compare the raw text.
    return paths, uris

def stale_after_field(args: argparse.Namespace) -> str:
    value = (getattr(args, "stale_after", "") or "").strip()
    if value and parse_instant(value) is None:
        sys.exit(f"[sb] --stale-after must be an ISO date or date-time: {value}")
    return f"stale_after: {value}\n" if value else ""

def cmd_add(vault: Path, args: argparse.Namespace) -> int:
    vault = vault.resolve()  # Normalize once; target links are resolved paths.
    stale_after = stale_after_field(args)
    args.title = args.title.strip()
    args.type = args.type.strip()
    if not args.title or any(c in args.title for c in "\r\n"):
        sys.exit("[sb] Title must be nonempty and single-line")
    if not args.type or any(c in args.type for c in "\r\n"):
        sys.exit("[sb] --type must be nonempty and single-line")
    if args.type in PAGE_FOLDERS:
        sys.exit(f"[sb] `add -t {args.type}` would write a dated note; "
                 f"use `page {args.type}` for a maintained {args.type} page")
    if args.status not in VALID_STATUS:
        sys.exit(f"[sb] --status must be one of {VALID_STATUS}")
    # Placeholder location: links are rendered relative to the day folder the note lands in.
    note = vault / "notes" / dt.date.today().isoformat() / f"{slugify(args.title)}.md"
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    origins = project_origins(args)
    sources = [url.strip() for url in args.source if url.strip()]
    raw_body = getattr(args, "body", "")
    body_file = getattr(args, "body_file", None)
    if body_file is not None:
        if raw_body:
            sys.exit("[sb] --body and --body-file cannot be used together")
        raw_body = supplied_body(args)
    try:
        body = format_markdown_body(raw_body, args.title)
    except ValueError as exc:
        sys.exit(f"[sb] invalid Markdown body: {exc}")
    reject_wikilinks(body)
    try:
        check_citations(vault, note, body)
    except ValueError as exc:
        sys.exit(f"[sb] {exc}")
    if args.status != "draft":
        for label, target in md_links(body):
            resolved = resolve_link(vault, note, target).resolve()
            if not resolved.is_relative_to(vault) or not resolved.exists():
                sys.exit(f"[sb] invalid Markdown body: link target not found in bundle: [{label}]({target})")

    related: list[tuple[Path, str]] = []
    seen_related: set[Path] = set()
    for raw_path in getattr(args, "related", []) or []:
        target = related_target(vault, raw_path)
        if target not in seen_related:
            related.append((target, parse_note(target, vault)["title"]))
            seen_related.add(target)

    predecessor = None
    if args.supersedes:
        target = mutable_note(vault, args.supersedes)
        if top_folder(vault, target) in PAGE_FOLDERS.values():
            sys.exit(f"[sb] --supersedes takes an atomic note; revise the maintained page with "
                     f"`page` and --expect-sha256 instead: {args.supersedes}")
        if not re.match(r"^---\s*\n.*?\n---\s*\n?", target.read_text(encoding="utf-8"), re.S):
            sys.exit(f"[sb] --supersedes: concept has no frontmatter: {args.supersedes}")
        predecessor = target
    fm = f"type: {json.dumps(args.type, ensure_ascii=False)}\n"
    if args.status != "stable":
        fm += f"status: {args.status}\n"
    fm += f"generated: {{ by: {ACTOR}, at: {now_utc()} }}\n" + stale_after
    if tags:
        fm += f"tags: {json.dumps(tags, ensure_ascii=False)}\n"
    if origins:
        fm += f"origin_projects: {json.dumps(origins)}\n"
    if sources:
        src = "\n".join(
            f"  - {{ resource: {json.dumps(url, ensure_ascii=False)} }}"
            for url in sources
        )
        fm += f"sources:\n{src}\n"
    sections = [f"# {args.title}", body]
    if predecessor is not None:
        sections.extend((
            "## Supersedes",
            f"- {markdown_link(note, predecessor, parse_note(predecessor, vault)['title'])}",
        ))
    if related:
        sections.extend((
            "## Related",
            "\n".join(f"- {markdown_link(note, target, title)}" for target, title in related),
        ))
    try:
        source_links = [source_link(vault, note, source, i) for i, source in enumerate(sources, 1)]
    except ValueError as exc:
        sys.exit(str(exc))
    if source_links:
        sections.extend(("## Sources", "\n".join(f"- {link}" for link in source_links)))
    rendered_sections = "\n\n".join(sections)
    note = create_exclusive(vault, "notes", args.title, f"---\n{fm}---\n\n{rendered_sections}\n")
    write_log(vault, "Note", f"`{note.relative_to(vault).as_posix()}` created")
    if predecessor is not None:
        # Write successfully before deprecation; never leave a predecessor without a successor.
        successor_rel = urllib.parse.quote(
            os.path.relpath(note, predecessor.parent).replace(os.sep, "/"), safe="/-._~",
        )
        deprecate(vault, predecessor, successor_rel, args.title)
    print(f"[sb] created dated note (not a maintained page): {note}")
    return cmd_index(vault)

def cmd_page(vault: Path, args: argparse.Namespace) -> int:
    """Create or explicitly revise one stable-path wiki page; synthesis is the agent's job."""
    vault = vault.resolve()
    title = args.title.strip()
    if not title or any(c in title for c in "\r\n"):
        sys.exit("[sb] page title must be a single nonempty line")
    stale_after = stale_after_field(args)
    folder = vault / PAGE_FOLDERS[args.kind]
    page = folder / f"{slugify(title)}.md"
    if page.name in RESERVED:
        sys.exit("[sb] page title resolves to a reserved navigation filename; choose another title")
    if not page.exists() and args.expect_sha256:
        # A page whose title changed by hand stays addressable by its current hash.
        page = next((p for p in sorted(folder.glob("*.md")) if p.name not in RESERVED
                     and hashlib.sha256(p.read_bytes()).hexdigest() == args.expect_sha256), page)
    if page.exists():
        mutable_note(vault, str(page.relative_to(vault)))
    old = page.read_bytes() if page.exists() else None
    digest = hashlib.sha256(old).hexdigest() if old is not None else ""
    if old is None and (args.expect_sha256 or args.reason):
        sys.exit(f"[sb] no {args.kind} page matches this title or --expect-sha256; "
                 "a new page takes neither --expect-sha256 nor --reason")
    if old is not None and (args.expect_sha256 != digest or not args.reason.strip()):
        sys.exit(f"[sb] page exists; revision requires --expect-sha256 {digest} and a nonblank --reason")
    origins = project_origins(args, _capture_fields(page).get("origin_projects", "") if old is not None else "")
    if old is None and not args.source and not args.related:
        sys.exit("[sb] page requires at least one --source or --related evidence path")
    try:
        body = format_markdown_body(supplied_body(args), title)
    except ValueError as exc:
        sys.exit(f"[sb] page body: {exc}")
    status = args.status or (parse_note(page, vault)["status"] if old is not None else "draft")
    if status not in ("draft", "stable"):
        sys.exit(f"[sb] page is `{status}`; pass --status draft or --status stable to revise it")
    reject_wikilinks(body)
    for label, target in md_links(body):
        resolved = resolve_link(vault, page, target).resolve()
        if not resolved.is_relative_to(vault) or not resolved.is_file():
            sys.exit(f"[sb] page link target not found: [{label}]({target})")
    try:
        check_citations(vault, page, body)
    except ValueError as exc:
        sys.exit(f"[sb] {exc}")
    related: list[str] = []
    for rel in dict.fromkeys(args.related):
        target = related_target(vault, rel, exclude=page)
        related.append(markdown_link(page, target, parse_note(target, vault)["title"]))
    try:
        sources = [source_link(vault, page, source, i) for i, source in enumerate(args.source, 1)]
    except ValueError as exc:
        sys.exit(str(exc))
    if old is not None and not args.drop_evidence:
        old_related, old_sources = evidence_set(old.decode("utf-8", errors="replace"))
        new_related = {link.split("](", 1)[1].rstrip(")") for link in related}
        # An evidence anchor (capture#heading) in the old body counts as evidence too.
        lost_citations = (citation_set(vault, page, old.decode("utf-8", errors="replace"))
                          - citation_set(vault, page, body))
        removed = sorted(
            {urllib.parse.unquote(os.path.normpath(os.path.join(page.parent.relative_to(vault), p)))
             for p in old_related - new_related} | (old_sources - set(args.source)) | lost_citations)
        if removed:
            sys.exit("[sb] revision would remove evidence: " + ", ".join(removed)
                     + "; pass it again, or add --drop-evidence to withdraw it")
    if not args.source and not args.related:
        sys.exit("[sb] page requires at least one --source or --related evidence path")
    fm = f"type: {json.dumps(args.kind)}\nstatus: {status}\n"
    fm += f"generated: {{ by: {ACTOR}, at: {now_utc()} }}\n" + stale_after
    if args.tags and args.tags.strip():
        fm += f"tags: {json.dumps([t.strip() for t in args.tags.split(',') if t.strip()], ensure_ascii=False)}\n"
    aliases = getattr(args, "alias", None)
    if aliases is not None:
        aliases = list(dict.fromkeys(a.strip() for a in aliases if a.strip()))
        if any(any(c in a for c in "\r\n") for a in aliases):
            sys.exit("[sb] --alias must be single-line")
        if aliases:
            fm += f"aliases: {json.dumps(aliases, ensure_ascii=False)}\n"
    if origins:
        fm += f"origin_projects: {json.dumps(origins)}\n"
    if args.source:
        fm += "sources:\n" + "".join(
            f"  - {{ resource: {json.dumps(source, ensure_ascii=False)} }}\n" for source in args.source
        )
    if old is not None:
        header = re.match(r"^---\s*\n(.*?)\n---\s*\n?", old.decode("utf-8"), re.S)
        if header:
            # Preserve owner YAML verbatim rather than reserializing a partial parse.
            metadata = header.group(1) + "\n"
            replaced = {"type", "status", "generated", "verified", "sources", "origin_projects"}
            if args.tags is not None:
                replaced.add("tags")
            if aliases is not None:
                replaced.add("aliases")
            if stale_after:
                replaced.add("stale_after")
            fields = list(FRONTMATTER_FIELD.finditer(metadata))
            fm += metadata[:fields[0].start()] if fields else metadata
            for i, field in enumerate(fields):
                if field.group(1).strip("'\"") not in replaced:
                    end = fields[i + 1].start() if i + 1 < len(fields) else len(metadata)
                    fm += metadata[field.start():end]
    sections = [f"# {title}", body]
    if related:
        sections.extend(("## Related", "\n".join(f"- {link}" for link in related)))
    if sources:
        sections.extend(("## Sources", "\n".join(f"- {link}" for link in sources)))
    if old is not None and parse_note(page, vault)["title"] != title:
        target = folder / f"{slugify(title)}.md"
        if target != page:
            sys.exit(f"[sb] retitling would change the page path from {page.name} to {target.name}; "
                     "links would break. Keep a title with the same slug, or rename by hand and update links.")
    rendered = f"---\n{fm}---\n\n" + "\n\n".join(sections) + "\n"
    # Compare without the generation stamp, so the outcome never depends on the clock second.
    def unstamped(text: str) -> str:
        return re.sub(r"^generated:.*$", "", text, count=1, flags=re.M)
    if old is not None and unstamped(rendered) == unstamped(old.decode("utf-8", errors="replace")):
        sys.exit("[sb] revision changes nothing; the page is unchanged")
    archive: Path | None = None
    if old is not None:
        stem = vault / ".history" / page.parent.name / page.stem / f"{now_utc().replace(':', '')}-{digest[:12]}"
        stem.parent.mkdir(parents=True, exist_ok=True)
        archive = stem.with_name(stem.name + ".txt")
        suffix = 2
        while True:  # Never replace an archive another revision wrote in the same second.
            try:
                with archive.open("xb") as stream:
                    stream.write(old)
                break
            except FileExistsError:
                archive = stem.with_name(f"{stem.name}-{suffix}.txt")
                suffix += 1
    atomic_write_text(page, rendered)
    if archive is not None:
        write_log(vault, "Wiki revision", f"`{page.relative_to(vault)}`: {args.reason} — prior `{archive.relative_to(vault)}` (SHA-256 {digest})")
    else:
        write_log(vault, "Wiki page", f"`{page.relative_to(vault)}` created")
    print(f"[sb] wiki page: {page}")
    return cmd_index(vault)

def pending_capture_note(vault: Path) -> str:
    """Capture is not integration: say how many captures nothing cites yet."""
    pending = len(uncited_captures(vault))
    if not pending:
        return ""
    return (f"\n[sb] {pending} capture(s) in this bundle are not cited by any note or page; "
            "compile supported findings or defer explicitly")

def portable_preflight(vault: Path, args: argparse.Namespace) -> tuple[Path | None, Path | None]:
    """Validate portable options before the lock or any write (spec 0006 A2).

    Returns (resolved repo: file, unresolved link target); both None outside repo:.
    An explicitly given --source-id, even an empty one, always means portable mode.
    """
    source_id = getattr(args, "source_id", None)
    version = getattr(args, "source_version", None)
    project_root = getattr(args, "project_root", None)
    if source_id is None:
        if version is not None or project_root is not None:
            raise ValueError("--source-version and --project-root need --source-id (portable capture)")
        return None, None
    root = Path(project_root).expanduser() if project_root else vault.resolve().parent
    repo_file = portable_source(source_id, args.source, version or "", root)
    # The link keeps the repo: path as written, so it never follows a symlink's target.
    return repo_file, (root.resolve() / args.source[5:] if repo_file is not None else None)

def capture_frontmatter(at: str, scope: str, address: str, body_hash: str, original_hash: str,
                        source_id: str = "", version: str = "", origins: list[str] | tuple = ()) -> str:
    """Frontmatter lines of a capture; shared by `capture` and the twins `repair` writes."""
    frontmatter = (f'type: "source"\n'
                   f'generated: {{ by: {ACTOR}, at: {at} }}\n'
                   f'capture_scope: {json.dumps(scope)}\n'
                   f'source_uri: {json.dumps(address, ensure_ascii=False)}\n'
                   f'content_sha256: {body_hash}\n'
                   f'original_sha256: {original_hash}\n'
                   f'sources:\n  - {{ resource: {json.dumps(address, ensure_ascii=False)} }}\n')
    if source_id:
        frontmatter += (f"source_id: {json.dumps(source_id)}\n"
                        f"source_address: {json.dumps(address, ensure_ascii=False)}\n")
        if version:
            frontmatter += f"source_version: {json.dumps(version)}\n"
    if origins:
        frontmatter += f"origin_projects: {json.dumps(list(origins))}\n"
    return frontmatter

def portable_original_link(snapshot: Path, address: str, version: str, repo_target: Path | None) -> str:
    """A repo: file as a relative link; any other portable address as inert text."""
    if repo_target is not None:
        return markdown_link(snapshot, repo_target, address[5:])
    # Backticks are refused, so the address stays inert text.
    return f"Source address: `{address}`" + (f", version `{version}`" if version else "")

def capture_document(frontmatter: str, title: str, body: str, original_links: list[str],
                     previous_link: str | None) -> str:
    sections = [f"# {title}", body, "## Original", "\n".join(original_links)]
    if previous_link is not None:
        sections.extend(("## Previous capture", f"- {previous_link}"))
    return f"---\n{frontmatter}---\n\n" + "\n\n".join(sections) + "\n"

def cmd_capture(vault: Path, args: argparse.Namespace) -> int:
    """Keep supplied source text as an immutable, repeat-safe Markdown snapshot."""
    vault = vault.resolve()
    title = args.title.strip()
    if not title or any(c in title for c in "\r\n"):
        sys.exit("[sb] capture title must be a single nonempty line")
    origins = project_origins(args)
    archive_original = getattr(args, "archive_original", False)
    if archive_original and not args.original:
        sys.exit("[sb] capture: --archive-original requires --original")
    try:
        repo_file, repo_link_target = portable_preflight(vault, args)
    except ValueError as exc:
        sys.exit(f"[sb] capture: {exc}")
    source_id = args.source_id or ""
    version = args.source_version or ""
    original = Path(args.original).expanduser().resolve() if args.original else repo_file
    if original is None and not source_id and args.source.startswith("file://"):
        original = Path(urllib.parse.unquote(args.source[7:])).expanduser()
        original = (original if original.is_absolute() else vault / original).resolve()
    if original is not None and not original.is_file():
        sys.exit(f"[sb] capture: original file not found: {original}")
    body = supplied_body(args)
    if not body.strip():
        sys.exit("[sb] capture: source text must not be empty")
    try:
        original_hash = file_sha256(original) if original is not None else ""
    except OSError as exc:
        sys.exit(f"[sb] capture: {exc}")
    body_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
    previous = None
    previous_at: tuple = ()
    replaced: set[str] = set()  # Chain members another member names as its previous capture.
    chain_latest: list[tuple[tuple, Path]] = []
    archived_copy = (original if archive_original and original is not None
                     and any(original.is_relative_to(vault / folder) for folder in ("_raw", "raw")) else None)
    for path in (vault / "sources").rglob("*.md"):
        if path.name in RESERVED:
            continue
        meta = _capture_fields(path)
        if archive_original and archived_copy is None and meta.get("original_sha256") == original_hash:
            archived_copy = preserved_original(vault, path, meta, original_hash)
        # One chain per source ID; captures without an ID chain by URI. The two never mix.
        in_chain = (meta.get("source_id") == source_id if source_id
                    else not meta.get("source_id") and meta.get("source_uri") == args.source)
        if (not in_chain or meta.get("capture_scope") not in ("full", "excerpt")
                or not re.fullmatch(r"[0-9a-f]{64}", meta.get("content_sha256", ""))):
            continue  # Ignore unrelated and unmarked or malformed captures.
        # Capture time is immutable; mtime changes when a capture is verified.
        # Ties within one second fall back to the collision suffix: doc.md < doc-2.md < doc-10.md.
        stamp = (re.search(r"\bat: *([^ ,}]+)", meta.get("generated", "")) or ["", ""])[1]
        number = 1
        suffix = re.fullmatch(r"(.+)-(\d+)", path.stem)
        if suffix is not None and (path.parent / f"{suffix.group(1)}.md").exists():
            number = int(suffix.group(2))  # A collision suffix only when the base file exists.
        captured_at = (stamp, path.parent.as_posix(), number)
        # Only the trailing section the CLI generates counts, never a quoted example in the text.
        link = PREVIOUS_TAIL_RE.search(path.read_text(encoding="utf-8", errors="replace"))
        if link:
            replaced.add(os.path.realpath(resolve_link(vault, path, link.group(1))))
        if previous is None or captured_at > previous_at:
            previous, previous_at = path, captured_at
        chain_latest.append((captured_at, path))
        if (meta["content_sha256"] == body_hash and meta["capture_scope"] == args.scope
                and (not source_id or meta.get("source_uri") == args.source
                     and meta.get("source_version", "") == version)
                and meta.get("original_sha256", "") == original_hash
                and set(meta.get("origin_projects", "").split(", ") if meta.get("origin_projects") else []) == set(origins)
                and (not archive_original or preserved_original(vault, path, meta, original_hash) is not None)):
            print(f"[sb] existing capture: {path}{pending_capture_note(vault)}")
            return 0
    if previous is not None:
        # Captures from the same second may differ in title, so the collision suffix cannot
        # order them; within that second prefer the one no other chain member replaced.
        tied = [p for at, p in chain_latest if at[0] == previous_at[0]]
        heads = [p for p in tied if os.path.realpath(p) not in replaced]
        if len(tied) > 1 and len(heads) == 1:
            previous = heads[0]
    snapshot = dated_path(vault, "sources", title, dt.date.today().isoformat())
    if source_id:
        link = portable_original_link(snapshot, args.source, version, repo_link_target)
    else:
        try:
            link = source_link(vault, snapshot, args.source, 1)
        except ValueError as exc:
            sys.exit(f"[sb] capture: {exc}")
    frontmatter = capture_frontmatter(now_utc(), args.scope, args.source, body_hash, original_hash,
                                      source_id, version, origins)
    original_links = [f"- {link}"]
    if original is not None:
        if not source_id:  # A portable capture never records a local path.
            frontmatter += f'original_uri: {json.dumps(original.as_uri(), ensure_ascii=False)}\n'
        if archive_original:
            if archived_copy is None:
                archived_copy = vault / "_raw" / f"{snapshot.parent.name}-{snapshot.stem}" / original.name
                archived_copy.parent.mkdir(parents=True, exist_ok=True)
                try:
                    with original.open("rb") as source_file, archived_copy.open("xb") as target_file:
                        shutil.copyfileobj(source_file, target_file)
                except OSError as exc:
                    sys.exit(f"[sb] capture: cannot preserve original without overwriting: {exc}")
            frontmatter += f'preserved_original: {json.dumps(archived_copy.relative_to(vault).as_posix(), ensure_ascii=False)}\n'
            original_links.append(f"- {markdown_link(snapshot, archived_copy, 'Preserved original')}")
        elif not source_id and original.as_uri() != args.source:
            original_links.append(f"- {source_link(vault, snapshot, original.as_uri(), 2)}")
    previous_link = (markdown_link(snapshot, previous, parse_note(previous, vault)["title"])
                     if previous is not None else None)
    snapshot.parent.mkdir(parents=True, exist_ok=True)
    try:
        # newline="" keeps the supplied line endings that content_sha256 covers.
        with snapshot.open("x", encoding="utf-8", newline="") as output:
            output.write(capture_document(frontmatter, title, body, original_links, previous_link))
    except OSError as exc:
        sys.exit(f"[sb] capture: cannot create snapshot: {exc}")
    shown = f"`{args.source}`" if source_id else args.source  # A portable address stays inert text.
    write_log(vault, "Source capture", f"`{snapshot.relative_to(vault)}` from {shown}")
    print(f"[sb] captured: {snapshot}{pending_capture_note(vault)}")
    return cmd_index(vault)

def cmd_idea(vault: Path, text: str, args: argparse.Namespace) -> int:
    # argparse only sets the selected subparser's defaults; supply missing fields.
    args.title = text.strip().rstrip(".")
    args.type = "insight"
    args.status = "draft"
    args.body = text
    args.supersedes = getattr(args, "supersedes", "")
    args.source = getattr(args, "source", [])
    return cmd_add(vault, args)

def cmd_verify(vault: Path, rel: str, by: str) -> int:
    """OKF §5.2/§5.3: append a verification entry; the actor kind sets the trust tier."""
    vault = vault.resolve()
    by = by.strip()
    if not re.fullmatch(r"[a-z]+:[\w@./+-]+", by):
        sys.exit("[sb] --by must be <kind>:<id>, e.g. human:alice after a real human review or agent:claude")
    target = mutable_note(vault, rel, allow_source=True)
    # newline="" keeps a capture's CRLF body byte-identical to its content_sha256.
    with target.open(encoding="utf-8", newline="") as stream:
        text = stream.read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        sys.exit(f"[sb] verify: missing frontmatter: {rel}")
    meta = m.group(1)
    new_entry = f"{{ by: {json.dumps(by, ensure_ascii=False)}, at: {now_utc()} }}"
    vm = re.search(r"^verified:[^\n]*(?:\n[ \t]+[^\n]*)*", meta, re.M)
    if vm:
        block = vm.group(0)
        value = strip_flow_comment(block)
        inline = re.fullmatch(r"verified:\s*(\{[^}]*\})\s*", value)
        flow = re.fullmatch(r"verified:\s*\[(.*)\]\s*", value, re.S)
        if inline:
            new_block = f"verified:\n  - {inline.group(1)}\n  - {new_entry}"
        elif flow:
            entries = [e.strip() for e in re.findall(r"\{[^}]*\}", flow.group(1))]
            new_block = "verified:\n" + "".join(f"  - {e}\n" for e in [*entries, new_entry]).rstrip("\n")
        else:
            new_block = block.rstrip() + f"\n  - {new_entry}"
        meta = meta.replace(block, new_block, 1)
    else:
        meta = meta.rstrip("\n") + f"\nverified: {new_entry}\n"
    with target.open("w", encoding="utf-8", newline="") as stream:
        stream.write(f"---\n{meta}\n---\n" + text[m.end():])
    write_log(vault, "Update", f"verified `{target.relative_to(vault)}` by {by} — {now_utc()}")
    print(f"[sb] verified: {rel} (by {by})")
    return cmd_index(vault)

RETRACTED = b"[RETRACTED]"

def read_retract_value() -> str:
    """The value to remove: stdin, or a hidden prompt in a terminal; never an argument."""
    if sys.stdin.isatty():
        import getpass
        value = getpass.getpass("Value to retract (not echoed): ")
    else:
        try:
            value = sys.stdin.buffer.read().decode("utf-8")
        except UnicodeDecodeError:
            sys.exit("[sb] retract: input is not valid UTF-8")
    # A pipe or echo appends one line ending; it is not part of the value.
    for ending in (chr(13) + chr(10), chr(10)):
        if value.endswith(ending):
            value = value[: -len(ending)]
            break
    if not value.strip() or value != value.strip():
        sys.exit("[sb] retract: value must be nonempty and without surrounding whitespace")
    return value

def retract_scan(vault: Path, value: str) -> tuple[dict, dict, list, list]:
    """(text file -> count, text file -> rewritten bytes, untouched files, path names) holding the value.

    Untouched files are binaries and symlinks leaving the bundle. Matched forms: the exact text,
    its JSON string escape (frontmatter) and its percent-encoding (links).
    shortcut: base64 and hex forms are not matched; upgrade when a real case needs them.
    """
    needles = list(dict.fromkeys([
        value, json.dumps(value, ensure_ascii=False)[1:-1], urllib.parse.quote(value, safe=""),
    ]))
    encoded = [needle.encode("utf-8") for needle in needles]
    texts: dict[Path, int] = {}
    rewritten: dict[Path, bytes] = {}
    untouched: list[Path] = []
    named: list[Path] = []
    for path in sorted(candidate for candidate in vault.rglob("*") if candidate.is_file()):
        if path.name == ".sb.lock" or path == db_path(vault):
            continue  # The lock is not content; the index is rebuilt instead of scanned.
        if value in path.relative_to(vault).as_posix():
            named.append(path)
        try:
            data = path.read_bytes()
        except OSError as exc:
            sys.exit(f"[sb] retract: cannot read {path.relative_to(vault)}: {exc}")
        count = sum(data.count(needle) for needle in encoded)
        if not count:
            continue
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            untouched.append(path)
            continue
        if not path.resolve().is_relative_to(vault):
            untouched.append(path)  # A symlink out of the bundle is read, never rewritten.
            continue
        for needle in encoded:
            data = data.replace(needle, RETRACTED)
        texts[path] = count
        rewritten[path] = data
    return texts, rewritten, untouched, named

def retract_path(vault: Path, path: Path, value: str) -> str:
    """A printable relative path; any segment holding the value is withheld."""
    rel = path.relative_to(vault).as_posix()
    if value not in rel:
        return rel
    parent = path.parent.relative_to(vault).as_posix()
    if parent != "." and value not in parent:
        return f"{parent}/<name withheld: contains the value>"
    return "<path withheld: contains the value>"

def cmd_retract(vault: Path, value: str, apply: bool) -> int:
    """Remove a value from every text file under the bundle: the one sanctioned rewrite of
    captures, .history/, _raw/ text and personal/. Dry run by default; the value is never printed."""
    vault = vault.resolve()
    texts, rewritten, untouched, named = retract_scan(vault, value)
    if not apply:
        print(f"[sb] retract dry-run: {len(texts)} text file(s), {len(untouched)} binary file(s), "
              f"{len(named)} path name(s) contain the value; nothing changed")
        for path, count in texts.items():
            print(f"    {count}  {retract_path(vault, path, value)}")
        for path in untouched:
            print(f"    binary or outside the bundle, not modified: {retract_path(vault, path, value)}")
        for path in named:
            print(f"    path name, rename by hand: {retract_path(vault, path, value)}")
        if texts:
            print("    index.db will be rebuilt on --apply")
        return 0
    for path, data in rewritten.items():
        atomic_write_bytes(path, data)
    if rewritten:
        shown = ", ".join(retract_path(vault, path, value) for path in rewritten)
        write_log(vault, "Retraction",
                  f"{len(rewritten)} file(s) rewritten ({shown}); {len(untouched)} binary and "
                  f"{len(named)} path name(s) reported, not modified — {now_utc()}")
        cmd_index(vault)
    texts, _, untouched, named = retract_scan(vault, value)
    for path in list(texts) + untouched + named:
        print(f"    remains: {retract_path(vault, path, value)}")
    remaining = len(texts) + len(untouched) + len(named)
    print(f"[sb] retract --apply: {len(rewritten)} text file(s) rewritten, {remaining} location(s) remain")
    return 0 if not remaining else 1

def init_languages(language: str | None, search_languages: str | None) -> tuple[str, tuple[str, ...]]:
    """Validate init's language options; a given option must hold a real code, never blanks."""
    codes = [] if search_languages is None else [code.strip() for code in search_languages.split(",")]
    given = ([] if language is None else [language.strip()]) + codes
    if any(not LANGUAGE_RE.fullmatch(code) for code in given):
        raise ValueError("--language and --search-languages take language codes such as de, en or pt-BR")
    return (language or "").strip(), tuple(dict.fromkeys(codes))

def cmd_init(vault: Path, language: str | None = None, search_languages: str | None = None) -> int:
    """Create missing OKF bundle structure and print the AGENTS.md hook."""
    vault = vault.resolve()
    try:
        language, searched = init_languages(language, search_languages)
    except ValueError as exc:
        sys.exit(f"[sb] init: {exc}")
    if (language or searched) and is_bundle(vault):
        # Language options only shape a new bundle; an existing one stays untouched.
        print(f"[sb] {vault} is already a bundle; nothing written. State the wiki and search "
              "languages under 'Owner conventions' in its schema.md")
        return 0
    create_bundle(vault, language, searched)
    print(f"[sb] OKF v0.2 bundle ready: {vault}")
    try:
        hook_vault = vault.relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        # A bundle outside the project (e.g. the global one) needs no project hook;
        # an absolute path would not survive another checkout or machine.
        print("[sb] Bundle is outside the current directory; no project AGENTS.md hook printed.")
    else:
        print("[sb] Add this block to the project's AGENTS.md:\n")
        print(HOOK_BLOCK.format(vault=hook_vault))
    return cmd_index(vault)
