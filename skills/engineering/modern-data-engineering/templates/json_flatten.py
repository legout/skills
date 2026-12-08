#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["polars"]
# ///
"""Template: messages (list of dicts with nested lists) -> one flat table, no Python loop over rows or items.

Copy it and adapt SCHEMA and the explode/unnest chain. Decide the grain first: one row per what?
"""
import polars as pl

PLACE = pl.Struct({"n": pl.Int64, "x": pl.Float64, "occupied": pl.Boolean, "sn": pl.String})  # measurements: Float64, never a narrower guess
SCHEMA = {
    "offset": pl.Int64,
    "payload": pl.Struct({"hangers": pl.List(pl.Struct({"id": pl.String, "ts": pl.String, "places": pl.List(PLACE)}))}),
}


def flatten(messages: list[dict]) -> pl.DataFrame:
    return (
        pl.DataFrame(messages, schema=SCHEMA, strict=False)  # no 100-row inference (1.5 -> 1); Float64 + strict=False takes int and float
        .select("offset", pl.col("payload").struct.field("hangers").alias("h"))
        .explode("h").unnest("h")  # grain 1: one row per hanger (an empty list becomes one null row: filter it if unwanted)
        .with_columns(pl.col("ts").str.to_datetime(time_zone="UTC"))
        .explode("places").unnest("places")  # grain 2: one row per place; parallel lists: explode them in ONE call
    )


if __name__ == "__main__":
    def msg(offset, x):
        places = [{"n": 1, "x": x, "occupied": True, "sn": "s1"}, {"n": 2, "x": 2, "occupied": False, "sn": None}]
        return {"offset": offset, "payload": {"hangers": [{"id": "A", "ts": "2026-01-01T00:00:00Z", "places": places}]}}

    out = flatten([msg(i, 1) for i in range(200)] + [msg(200, 1.5)])
    assert out.shape == (402, 7) and 1.5 in out["x"].to_list() and out["occupied"].to_list()[:2] == [True, False]
    print("ok")
