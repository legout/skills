#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["polars"]
# ///
"""Keyed value parity of two Parquet outputs (file, directory or glob). Not just counts/schema.

Usage: compare_outputs.py LEFT RIGHT --keys a,b [--tol 1e-6] [--ignore col,col]
Exit 0 identical; 1 differences (report on stdout); 2 usage/read error.
Limits: both sides are read fully into memory and keys must be unique, so use fixtures or one fully
defined partition. A Delta table (`_delta_log`) is rejected: export its active snapshot to Parquet first.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import polars as pl


def _scan(p: str) -> pl.LazyFrame:
    path = Path(p)
    if any(c in p for c in "*?["):
        target = p
    elif path.is_dir():
        if (path / "_delta_log").exists():
            raise ValueError(f"{p} is a Delta table: compare an exported snapshot, not its files")
        target = f"{p.rstrip('/')}/**/*.parquet"
    elif path.is_file():
        target = p
    else:
        raise FileNotFoundError(p)
    return pl.scan_parquet(target, hive_partitioning=True)


def _same(a: pl.Expr, b: pl.Expr, lt: pl.DataType, rt: pl.DataType, tol: float) -> pl.Expr:
    """Null-safe equality. Different dtypes are compared as numbers (floats with tol) or as text, never cast silently."""
    if lt.is_float() or rt.is_float():
        fa, fb = a.cast(pl.Float64), b.cast(pl.Float64)
        close = (fa == fb) | ((fa - fb).abs() <= tol) | (fa.is_nan() & fb.is_nan())
        return pl.when(fa.is_null() | fb.is_null()).then(fa.is_null() & fb.is_null()).otherwise(close)
    if lt == rt:
        return a.eq_missing(b)
    if lt.is_integer() and rt.is_integer():
        return a.cast(pl.Int128).eq_missing(b.cast(pl.Int128))
    return a.cast(pl.String).eq_missing(b.cast(pl.String))


def compare(left: pl.DataFrame, right: pl.DataFrame, keys: list[str], tol: float = 1e-6, ignore: list[str] | None = None) -> dict:
    ignore = ignore or []
    cols_l, cols_r = [c for c in left.columns if c not in ignore], [c for c in right.columns if c not in ignore]
    report: dict = {
        "rows": (left.height, right.height),
        "only_left_cols": sorted(set(cols_l) - set(cols_r)),
        "only_right_cols": sorted(set(cols_r) - set(cols_l)),
        "dup_keys": (left.select(keys).is_duplicated().sum(), right.select(keys).is_duplicated().sum()),
    }
    common_columns = [c for c in cols_l if c in cols_r and c not in keys]
    report["dtype_diffs"] = {c: (str(left.schema[c]), str(right.schema[c])) for c in common_columns if left.schema[c] != right.schema[c]}
    lhs, rhs = left.select(keys + common_columns), right.select(keys + common_columns)
    report["only_left_rows"] = lhs.join(rhs.select(keys), on=keys, how="anti", nulls_equal=True).height
    report["only_right_rows"] = rhs.join(lhs.select(keys), on=keys, how="anti", nulls_equal=True).height
    diffs: dict[str, int] = {}
    if any(report["dup_keys"]):  # a join on duplicate keys multiplies rows; the verdict is already "different"
        report["note"] = "duplicate keys: value comparison skipped"
    else:
        joined = lhs.join(rhs, on=keys, how="inner", suffix="__r", nulls_equal=True)
        for col in common_columns:
            same = _same(pl.col(col), pl.col(col + "__r"), left.schema[col], right.schema[col], tol)
            n = joined.select((~same).sum()).item()
            if n:
                diffs[col] = n
    report["value_diffs"] = diffs
    report["ok"] = not (
        report["only_left_cols"] or report["only_right_cols"] or report["only_left_rows"] or report["only_right_rows"]
        or report["dtype_diffs"] or diffs or report["rows"][0] != report["rows"][1] or any(report["dup_keys"])
    )
    return report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("left")
    ap.add_argument("right")
    ap.add_argument("--keys", required=True)
    ap.add_argument("--tol", type=float, default=1e-6)
    ap.add_argument("--ignore", default="")
    a = ap.parse_args()
    try:
        left, right = _scan(a.left).collect(), _scan(a.right).collect()
        rep = compare(left, right, a.keys.split(","), a.tol, [c for c in a.ignore.split(",") if c])
    except (pl.exceptions.PolarsError, OSError, ValueError) as e:  # read/usage errors exit 2, never "equal"
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    for k, v in rep.items():
        print(f"{k}: {v}")
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
