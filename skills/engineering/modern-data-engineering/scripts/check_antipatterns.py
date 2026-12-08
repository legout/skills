#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""AST lint for data-code anti-patterns (loops over rows, pandas, temp files, broad except, f-string SQL).

Usage: check_antipatterns.py PATH [PATH...] [--json]
Exit 0 checked and clean; 1 findings; 2 nothing checked (missing path, no .py files, unknown option).
Heuristic, not a proof: a hit means "justify or replace", no hit does not mean "good". It flags the common
forms only; it does not follow data flow, `while` loops or SQL built with `+`, `.format` or `%`.
Justify a reviewed false positive with `# lint: ok <reason>` on the flagged line.
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

ROW_METHODS = {"iterrows", "itertuples", "iter_rows", "rows", "to_dicts", "to_pylist", "row"}
ROW_APPLY = {"apply", "map_elements"}
TEMP_FUNCS = {"TemporaryFile", "NamedTemporaryFile", "TemporaryDirectory", "mkdtemp", "mkstemp"}
SQL_READERS = ("read_parquet", "read_csv", "read_json", "parquet_scan", "delta_scan")


BOUNDED = {"file", "path", "dir", "partition", "batch", "chunk", "topic", "job", "task", "root", "column", "col", "table"}
ROWISH = {"msg", "message", "rec", "record", "row", "event", "point"}


def _attr(node: ast.AST) -> str | None:
    return node.attr if isinstance(node, ast.Attribute) else getattr(node, "id", None)


def _tokens(node: ast.AST) -> set[str]:
    """Whole name parts, plural-insensitive: `files` -> `file`, `batches` -> `batch` (no substring matches)."""
    words = set(re.findall(r"[a-z]+", ast.unparse(node).lower()))
    return {w[: len(w) - n] for w in words for n in (0, 1, 2) if len(w) > n + 2}


def _bounded(iter_node: ast.AST, target: ast.AST) -> bool:
    """Iterating bounded units (files, partitions, batches), unless the loop variable says rows/messages."""
    if isinstance(iter_node, ast.Call) and _attr(iter_node.func) == "range" and all(isinstance(a, ast.Constant) for a in iter_node.args):
        return True
    return bool(_tokens(iter_node) & BOUNDED) and not (_tokens(target) & ROWISH)


class Lint(ast.NodeVisitor):
    def __init__(self) -> None:
        self.hits: list[tuple[int, str, str]] = []

    def add(self, node: ast.expr | ast.stmt | ast.ExceptHandler, rule: str, msg: str) -> None:
        self.hits.append((node.lineno, rule, msg))

    def visit_Import(self, node: ast.Import) -> None:
        for a in node.names:  # lint: ok names of one import statement
            if a.name.split(".")[0] in {"pandas", "tempfile"}:
                self.add(node, a.name.split(".")[0], f"import {a.name}")

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        root = (node.module or "").split(".")[0]
        if root in {"pandas", "tempfile"}:
            self.add(node, root, f"from {node.module} import ...")

    def _accumulates(self, node: ast.For) -> bool:
        for n in ast.walk(node):
            if isinstance(n, ast.Call) and _attr(n.func) in {"append", "extend", "setdefault", "add"}:
                return True
            if isinstance(n, (ast.Assign, ast.AugAssign)):
                tg = n.targets if isinstance(n, ast.Assign) else [n.target]
                if any(isinstance(t, ast.Subscript) for t in tg):
                    return True
        return False

    def visit_For(self, node: ast.For) -> None:
        it = node.iter
        # accumulate-in-loop = hand-written group/dedup/collect; fine only over bounded units (files, batches)
        if self._accumulates(node) and not _bounded(it, node.target):
            self.add(node, "accumulate-loop", f"for ... in {ast.unparse(it)[:40]}: builds lists/dicts per item; use a table operation unless bounded (files/batches)")
        if isinstance(it, ast.Call) and _attr(it.func) in ROW_METHODS:
            self.add(node, "row-loop", f"for over .{_attr(it.func)}()")
        # for ... in zip(a_list, b_list) of columns: usually row-wise python on column data
        if isinstance(it, ast.Call) and _attr(it.func) in {"zip", "enumerate"} and isinstance(node.target, (ast.Tuple, ast.Name)):
            self.add(node, "loop-review", f"for over {_attr(it.func)}(...): confirm bounded (files/partitions/batches), not rows")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        name = _attr(node.func)
        if name in TEMP_FUNCS:
            self.add(node, "tempfile", f"{name}()")
        if name in ROW_APPLY:
            axis1 = any(k.arg == "axis" and getattr(k.value, "value", None) == 1 for k in node.keywords)
            if name == "map_elements" or axis1:
                self.add(node, "row-udf", f"{name}{'(axis=1)' if axis1 else ''}: use native expressions")
        if name in {"iterrows", "itertuples", "iter_rows"}:
            self.add(node, "row-loop", f".{name}()")
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        t = node.type
        names = t.elts if isinstance(t, ast.Tuple) else [t]
        broad = t is None or any(isinstance(n, ast.Name) and n.id in {"Exception", "BaseException"} for n in names)
        reraises = any(isinstance(st, ast.Raise) and st.exc is None for st in node.body)  # log + bare `raise` is fine
        if broad and not reraises:
            self.add(node, "broad-except", "bare/broad except: catch the specific error, fail loudly on state reads")
        self.generic_visit(node)

    def visit_ListComp(self, node: ast.ListComp) -> None:
        if isinstance(node.elt, ast.Dict) and any(not _bounded(g.iter, g.target) for g in node.generators):
            self.add(node, "list-of-dicts", "comprehension builds a dict per item: build one table, then explode/select")
        self.generic_visit(node)

    def visit_JoinedStr(self, node: ast.JoinedStr) -> None:
        text = "".join(v.value for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str)).lower()
        interpolated = any(isinstance(v, ast.FormattedValue) for v in node.values)  # constant SQL is fine
        if interpolated and (any(r in text for r in SQL_READERS) or ("select " in text and " from " in text)):
            self.add(node, "fstring-sql", "f-string SQL with interpolated values/paths: use parameters (`read_parquet(?)`)")
        self.generic_visit(node)


def lint_file(path: Path) -> list[dict]:
    try:
        tree = ast.parse(path.read_bytes(), filename=str(path))  # bytes: honours the encoding cookie
    except (SyntaxError, ValueError) as e:
        return [{"file": str(path), "line": getattr(e, "lineno", None) or 0, "rule": "syntax", "msg": str(e)}]
    v = Lint()
    v.visit(tree)
    source = path.read_text(encoding="utf-8", errors="replace").splitlines()
    first: dict[tuple[int, str], str] = {}
    for line, rule, msg in sorted(v.hits):  # lint: ok one file's hits; one hit per (line, rule)
        if "# lint: ok" not in source[line - 1]:
            first.setdefault((line, rule), msg)
    return [{"file": str(path), "line": line, "rule": rule, "msg": msg} for (line, rule), msg in first.items()]  # lint: ok JSON report rows


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    unknown = [a for a in argv if a.startswith("--") and a != "--json"]
    paths = [Path(a) for a in argv if not a.startswith("--")]
    missing = [str(p) for p in paths if not p.exists()]
    files = [f for p in paths for f in ([p] if p.is_file() else sorted(p.rglob("*.py")))]
    if unknown or missing or not files:
        print(f"ERROR: nothing checked (unknown option: {unknown}, missing path: {missing}, python files found: {len(files)})", file=sys.stderr)
        return 2
    hits = [h for f in files for h in lint_file(f)]
    if as_json:
        print(json.dumps(hits, indent=2))
    else:
        for h in hits:
            print(f"{h['file']}:{h['line']}: [{h['rule']}] {h['msg']}")
        print(f"{len(hits)} finding(s) in {len(files)} file(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
