#!/usr/bin/env python3
"""Unit gates for the conversion facts and the download. No network, no data
files.

1. tools/ogim.py is consistent: every layer names known styles and a default
   among them; every classed style has ascending breaks, one colour and one
   label per class; every collection id is unique and in COLLECTION_IDS.
2. The source-age style reads the same year in MapLibre as the build counts
   in SQL (the first four characters of SRC_DATE).
3. fetch() sends the generic User-Agent, waits on 429 as Retry-After says,
   resumes with a Range request, and refuses a file whose MD5 differs from
   the one Zenodo lists.
4. gpkg_layers() reads gpkg_contents and the geometry columns.

    python3 tests/test_build.py
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import sqlite3
import sys
import tempfile
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import ogim  # noqa: E402

failures: list[str] = []


def expect(cond: bool, msg: str) -> None:
    if not cond:
        failures.append(msg)
        print(f"FAIL  {msg}")


ids = [s["id"] for s in ogim.LAYERS.values()]
expect(len(ids) == len(set(ids)), f"duplicate collection ids {ids}")
expect(sorted(ids + [ogim.CATALOG_ID]) == sorted(ogim.COLLECTION_IDS),
       "COLLECTION_IDS is not the layers plus the source table")
for layer, spec in ogim.LAYERS.items():
    for sid in spec["styles"]:
        expect(sid in ogim.STEPS or sid in ogim.MATCHES, f"{layer}: unknown style {sid}")
    expect(spec["default"] in spec["styles"], f"{layer}: default {spec['default']} not a style")
    expect(spec["kind"] in ("point-small", "point-dense", "line-dense", "polygon"),
           f"{layer}: kind {spec['kind']}")
    expect(any(a.startswith("-z") for a in ogim.tippecanoe_args(spec["kind"])),
           f"{layer}: tippecanoe args lack a max zoom")
for sid, st in ogim.STEPS.items():
    b = st["breaks"]
    expect(b == sorted(b) and len(set(b)) == len(b), f"{sid}: breaks not ascending")
    expect(len(st["colours"]) == len(b) + 1 == len(st["labels"]),
           f"{sid}: {len(st['colours'])} colours, {len(st['labels'])} labels, {len(b)} breaks")
for sid, m in ogim.MATCHES.items():
    expect(any(k == m["column"] or k.startswith(m["column"] + "@") for k in ogim.PALETTES),
           f"{sid}: no palette for {m['column']}")
expect(ogim.colour_for("OGIM_STATUS", "NOT A STATUS") in (None, ogim.PALETTES["OGIM_STATUS"].get("_other")),
       "an unknown status must have no colour of its own")

# The source-age expression: ["to-number", ["slice", ["coalesce", get, "1900"], 0, 4]]
expr = ogim.STEPS["source-age"]["expr"]
expect(expr[0] == "to-number" and expr[1][0] == "slice" and expr[1][2:] == [0, 4],
       f"source-age expression {expr}")
expect("substr(SRC_DATE, 1, 4)" in ogim.STEPS["source-age"]["sql"],
       "source-age SQL must read the first four characters of SRC_DATE")

import make_catalog  # noqa: E402

# The temporal extent: yearly columns, then the production year (missing
# codes skipped), then the SRC_DATE range, then the publication date.
up_stub = {"published": "2026-11-24"}
base = {"columns": [["OGIM_ID", "BIGINT"]], "distributions": {}, "src_date": None}
for rep, want in [
    ({**base, "columns": [["MMCF_2012", "DOUBLE"], ["MMCF_2025", "DOUBLE"]]},
     ("2012-01-01T00:00:00Z", "2025-12-31T23:59:59Z")),
    ({**base, "distributions": {"PROD_YEAR": [[2022, 5], [-999, 1], [None, 1]]}},
     ("2022-01-01T00:00:00Z", "2022-12-31T23:59:59Z")),
    ({**base, "distributions": {"PROD_YEAR": [[-999, 1]]}, "src_date": ["2014-01-01", "2025-02-10", 0]},
     ("2014-01-01T00:00:00Z", "2025-02-10T23:59:59Z")),
    (base, ("2026-11-24T00:00:00Z", "2026-11-24T23:59:59Z")),
]:
    got = make_catalog.data_period(rep, up_stub)
    expect(got == want, f"data_period gave {got}, expected {want}")

# fill_table: an incomplete core column (REGION in basins) is listed, a
# complete one is not, and a complete layer-specific column is listed.
_r = {"rows": 10, "columns": [["REGION", "VARCHAR"], ["COUNTRY", "VARCHAR"],
                              ["AREA_KM2", "DOUBLE"], ["ATTRIBUTE_SCORE", "BIGINT"]],
      "filled": {"REGION": 9, "COUNTRY": 10, "AREA_KM2": 10, "ATTRIBUTE_SCORE": 10}}
_t = make_catalog.fill_table("basins", _r, ["REGION", "COUNTRY"])
expect("`REGION` | 9 | 90%" in _t, f"fill_table hid an incomplete core column:\n{_t}")
expect("`COUNTRY`" not in _t and "`ATTRIBUTE_SCORE`" not in _t,
       f"fill_table listed a complete shared column:\n{_t}")
expect("`AREA_KM2` | 10 | 100%" in _t, f"fill_table dropped a layer column:\n{_t}")

import build_data  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    body = b"x" * 1000
    up = {"record_id": "1", "file": {"key": "f.gpkg", "size": len(body),
                                     "md5": hashlib.md5(body).hexdigest(),
                                     "url": "https://zenodo.example/f.gpkg"}}
    calls: list[dict] = []
    sleeps: list[float] = []

    class Resp(io.BytesIO):
        def __init__(self, data: bytes, status: int):
            super().__init__(data)
            self.status = status

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    script: list = []

    def fake_urlopen(req, timeout=None):
        calls.append(dict(req.header_items()))
        step = script.pop(0)
        if isinstance(step, Exception):
            raise step
        return step

    saved = build_data.urllib.request.urlopen, build_data.time.sleep
    build_data.urllib.request.urlopen = fake_urlopen
    build_data.time.sleep = sleeps.append
    try:
        quiet = contextlib.redirect_stdout(io.StringIO())
        # A 429 with Retry-After, then a cut-off body, then the rest by Range.
        part = tmp / "a" / "src" / "1" / "f.gpkg.part"
        part.parent.mkdir(parents=True)
        err = urllib.error.HTTPError(up["file"]["url"], 429, "Too Many", {"Retry-After": "7"}, None)
        part.write_bytes(body[:400])
        script[:] = [err, Resp(body[400:], 206)]
        with quiet:
            got = build_data.fetch(tmp / "a", up)
        expect(got.read_bytes() == body, "fetch did not resume to the full file")
        expect(sleeps == [7], f"fetch waited {sleeps}, expected Retry-After 7")
        expect(all(c.get("User-agent") == ogim.USER_AGENT for c in calls),
               f"fetch headers {calls}")
        expect(calls[-1].get("Range") == "bytes=400-", f"no Range header: {calls[-1]}")
        # A body that ends early without an error, then the rest by Range.
        calls.clear()
        script[:] = [Resp(body[:300], 200), Resp(body[300:], 206)]
        with quiet:
            got = build_data.fetch(tmp / "d", up)
        expect(got.read_bytes() == body, "fetch did not resume after a short read")
        expect(calls[-1].get("Range") == "bytes=300-", f"short read not resumed: {calls}")
        # A complete .part left by a killed run: no request, straight to the MD5.
        calls.clear()
        done = tmp / "e" / "src" / "1" / "f.gpkg.part"
        done.parent.mkdir(parents=True)
        done.write_bytes(body)
        with quiet:
            got = build_data.fetch(tmp / "e", up)
        expect(got.read_bytes() == body and not calls, f"a complete part was fetched again: {calls}")
        # A file that does not match Zenodo's MD5 is refused and removed.
        script[:] = [Resp(b"y" * 1000, 200)]
        try:
            with quiet:
                build_data.fetch(tmp / "b", up)
            expect(False, "fetch accepted a file with the wrong MD5")
        except SystemExit:
            pass
        expect(not (tmp / "b" / "src" / "1" / "f.gpkg").exists()
               and not (tmp / "b" / "src" / "1" / "f.gpkg.part").exists(),
               "a bad download must leave nothing behind")
        # A 404 is not retried.
        script[:] = [urllib.error.HTTPError(up["file"]["url"], 404, "Not Found", {}, None)]
        try:
            with quiet:
                build_data.fetch(tmp / "c", up)
            expect(False, "fetch swallowed a 404")
        except urllib.error.HTTPError:
            pass
    finally:
        build_data.urllib.request.urlopen, build_data.time.sleep = saved

    # gpkg_layers on a minimal GeoPackage catalogue.
    g = tmp / "t.gpkg"
    db = sqlite3.connect(g)
    db.executescript("""
        CREATE TABLE gpkg_contents (table_name TEXT, data_type TEXT, identifier TEXT,
            description TEXT, last_change TEXT, min_x, min_y, max_x, max_y, srs_id INTEGER);
        CREATE TABLE gpkg_geometry_columns (table_name TEXT, column_name TEXT,
            geometry_type_name TEXT, srs_id INTEGER, z, m);
        CREATE TABLE Offshore_Platforms (fid INTEGER PRIMARY KEY, geom BLOB);
        INSERT INTO Offshore_Platforms (geom) VALUES (NULL), (NULL);
        INSERT INTO gpkg_contents VALUES ('Offshore_Platforms', 'features', 'x', '',
            '2026-09-17T00:00:00Z', 0, 0, 1, 1, 4326);
        INSERT INTO gpkg_geometry_columns VALUES ('Offshore_Platforms', 'geom', 'POINT', 4326, 0, 0);
    """)
    db.commit()
    db.close()
    layers = build_data.gpkg_layers(g)
    info = layers.get("Offshore_Platforms", {})
    expect(info.get("rows") == 2 and info.get("geometry_column") == "geom",
           f"gpkg_layers read {layers}")

if failures:
    raise SystemExit(1)
print("build gates passed")
