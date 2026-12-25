#!/usr/bin/env python3
"""Build one GeoParquet and one PMTiles per OGIM layer from the GeoPackage of
the Zenodo version tools/upstream.json pins.

    python3 tools/build_data.py --work ../ogim-work [--fresh] [--src FILE]

The GeoPackage is downloaded once to <work>/src/<record>/<file> (reused while
its MD5 matches what Zenodo lists; --fresh downloads it again), with a generic
User-Agent and a pause-and-retry on HTTP 429 and 403, one request at a time.

Per layer (tools/ogim.py LAYERS names the collection):

1. Read the layer with DuckDB's GDAL reader (ST_Read). Every attribute is
   copied unchanged, with its GeoPackage type; the geometry column `geom` is
   named `geometry`, and the GeoPackage row id `fid` is dropped (OGIM_ID is
   the key). OGIM's missing-value codes (N/A, -999, 1900-01-01) are
   kept as published.
2. Write GeoParquet 1.1: geometry unchanged (the GeoPackage is EPSG:4326,
   longitude first), a bbox covering column, rows in Hilbert order then by
   OGIM_ID, ZSTD.
3. Tile a column subset with tippecanoe into PMTiles (Web Mercator).

Guards stop the build: a layer in the GeoPackage that tools/ogim.py does not
know (a new layer needs a data review first) or a known layer that is gone,
a column with no description in tools/ogim.py COLUMNS, a geometry type the
layer did not have before, a row count that differs from the GeoPackage's,
an OGIM_ID that is null or repeated, a CATEGORY other than the layer's, or a
styled category value with no colour.

Outputs are built in a private staging directory and promoted into
<work>/publish/<collection>/ only after every layer built, with
tools/build_report.json (counts, content hashes, bbox, columns, value
distributions, source dates), which tools/make_catalog.py and tools/sync.py
read.
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ogim  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "tools" / "build_report.json"
UPSTREAM = ROOT / "tools" / "upstream.json"
INCOMPLETE = ".promotion-incomplete"
LOCK = ".build.lock"


def md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def lit(value) -> str:
    """A SQL string literal."""
    return "'" + str(value).replace("'", "''") + "'"


def ident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise SystemExit(f"guard failed: {msg}")


def fetch(work: Path, upstream: dict, fresh: bool = False) -> Path:
    """The GeoPackage of the pinned version, checked against Zenodo's MD5.

    Zenodo rate-limits: one request at a time, and on 429 or 403 wait (the
    Retry-After header, else a growing pause) and try again, five times at
    most. A partial download resumes with a Range request."""
    f = upstream["file"]
    dest = work / "src" / str(upstream["record_id"]) / f["key"]
    if dest.exists() and not fresh and dest.stat().st_size == f["size"] and md5(dest) == f["md5"]:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    if fresh:
        tmp.unlink(missing_ok=True)
    url = f["url"]
    for attempt in range(6):
        have = tmp.stat().st_size if tmp.exists() else 0
        if have >= f["size"]:
            break  # complete (or too long): the MD5 check below decides
        headers = {"User-Agent": ogim.USER_AGENT}
        if have:
            headers["Range"] = f"bytes={have}-"
        print(f"download {url} (from byte {have:,})", flush=True)
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                mode = "ab" if have and r.status == 206 else "wb"
                with tmp.open(mode) as out:
                    shutil.copyfileobj(r, out, 1 << 22)
        except urllib.error.HTTPError as exc:
            if exc.code not in (403, 429) or attempt == 5:
                raise
            wait = exc.headers.get("Retry-After")
            pause = int(wait) if wait and wait.isdigit() else 60 * 2 ** attempt
            print(f"HTTP {exc.code}; waiting {pause} s", flush=True)
            time.sleep(pause)
            continue
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            if attempt == 5:
                raise
            print(f"{exc}; retrying in 60 s", flush=True)
            time.sleep(60)
            continue
        # A connection closed early ends the copy without an error: keep the
        # part and resume it with a Range request.
        if tmp.stat().st_size < f["size"]:
            if attempt == 5:
                break
            print(f"short read ({tmp.stat().st_size:,} of {f['size']:,} bytes); resuming",
                  flush=True)
    got_size = tmp.stat().st_size if tmp.exists() else 0
    if got_size < f["size"]:
        raise SystemExit(f"{f['key']}: {got_size:,} of {f['size']:,} bytes after six "
                         f"attempts; {tmp} is kept, run again to resume")
    got = md5(tmp)
    if got_size != f["size"] or got != f["md5"]:
        tmp.unlink()
        raise SystemExit(f"{f['key']}: {got_size} bytes, md5 {got}; Zenodo lists "
                         f"{f['size']} bytes, md5 {f['md5']}")
    tmp.replace(dest)
    return dest


def gpkg_layers(src: Path) -> dict[str, dict]:
    """gpkg_contents of the GeoPackage: table name -> data type, geometry
    type, srs, last_change, and its row count."""
    con = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    try:
        out = {}
        rows = con.execute(
            "SELECT c.table_name, c.data_type, c.last_change, c.srs_id, g.geometry_type_name, "
            "g.column_name FROM gpkg_contents c LEFT JOIN gpkg_geometry_columns g "
            "USING (table_name) ORDER BY c.table_name").fetchall()
        for name, dtype, last_change, srs, gtype, gcol in rows:
            n = con.execute(f"SELECT count(*) FROM {ident(name)}").fetchone()[0]
            out[name] = {"data_type": dtype, "last_change": last_change, "srs_id": srs,
                         "geometry_type": gtype, "geometry_column": gcol, "rows": n}
        return out
    finally:
        con.close()


def connect(memory: str, threads: int):
    import duckdb
    con = duckdb.connect()
    con.execute(f"SET memory_limit={lit(memory)}")
    con.execute(f"SET threads={int(threads)}")
    con.execute("SET preserve_insertion_order = false")
    con.execute("INSTALL spatial; LOAD spatial")
    con.execute("SET geometry_always_xy = true")
    return con


def table_hash(con, path: Path) -> str:
    """Order-independent hash of a built Parquet file's rows, geometry
    normalized (automated-catalog-updates skill). tools/sync.py compares it."""
    inner = (f"SELECT * EXCLUDE (bbox) REPLACE (ST_AsWKB(ST_Normalize(geometry)) AS geometry) "
             f"FROM read_parquet({lit(path)})")
    return con.execute(f"SELECT sum(hash(t)::HUGEINT)::VARCHAR || ':' || count(*) "
                       f"FROM ({inner}) t").fetchone()[0]


def write_geoparquet(con, dest: Path, rows: int) -> tuple[list[float], list[str]]:
    """Write table `layer` as GeoParquet 1.1, Hilbert order, bbox covering."""
    ext = con.execute("""SELECT min(ST_XMin(geometry)), min(ST_YMin(geometry)),
                                max(ST_XMax(geometry)), max(ST_YMax(geometry)) FROM layer""").fetchone()
    types = sorted(t for (t,) in con.execute(
        "SELECT DISTINCT CASE WHEN ST_HasZ(geometry) THEN replace(ST_GeometryType(geometry)::VARCHAR, "
        "'_', '') || ' Z' ELSE ST_GeometryType(geometry)::VARCHAR END FROM layer").fetchall())
    names = {"POINT": "Point", "LINESTRING": "LineString", "POLYGON": "Polygon",
             "MULTIPOINT": "MultiPoint", "MULTILINESTRING": "MultiLineString",
             "MULTIPOLYGON": "MultiPolygon"}
    gtypes = sorted({names[t.split(" ")[0]] + (" Z" if t.endswith(" Z") else "") for t in types})
    geo = {"version": "1.1.0", "primary_column": "geometry",
           "columns": {"geometry": {
               "encoding": "WKB", "geometry_types": gtypes,
               "bbox": [float(v) for v in ext],
               "covering": {"bbox": {k: ["bbox", k] for k in ("xmin", "ymin", "xmax", "ymax")}}}}}
    # No "crs" key: GeoParquet's default, OGC:CRS84 (WGS 84, longitude first),
    # is the GeoPackage's EPSG:4326 in the axis order it stores.
    group = max(2048, min(100_000, rows // 8 or 2048))
    con.execute(f"""
        COPY (
          SELECT * EXCLUDE (geometry), ST_AsWKB(geometry) AS geometry,
                 struct_pack(xmin := ST_XMin(geometry), ymin := ST_YMin(geometry),
                             xmax := ST_XMax(geometry), ymax := ST_YMax(geometry)) AS bbox
          FROM layer
          ORDER BY ST_Hilbert(geometry, ST_Extent(ST_MakeEnvelope(-180, -90, 180, 90))), OGIM_ID
        ) TO {lit(dest)} (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE {group},
                          GEOPARQUET_VERSION 'NONE', KV_METADATA {{geo: {lit(json.dumps(geo))}}})""")
    return [round(float(v), 6) for v in ext], gtypes


def tile(con, src: Path, dest: Path, cid: str, spec: dict, threads: int) -> list[str]:
    cols = [c for c in ogim.TILE_COLUMNS_COMMON + spec.get("tile_columns", [])]
    have = {r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet({lit(src)})").fetchall()}
    cols = [c for c in dict.fromkeys(cols) if c in have]
    fgb = dest.with_name(f"{cid}.fgb")
    con.execute(f"""
        COPY (SELECT {', '.join(ident(c) for c in cols)}, ST_Force2D(geometry) AS geometry
              FROM read_parquet({lit(src)}))
        TO {lit(fgb)} (FORMAT gdal, DRIVER 'FlatGeobuf', SRS 'EPSG:4326')""")
    try:
        subprocess.run(["tippecanoe", "-o", str(dest), "--force", "-q", "-l", cid,
                        *ogim.tippecanoe_args(spec["kind"]), str(fgb)], check=True,
                       env={**__import__("os").environ, "TIPPECANOE_MAX_THREADS": str(threads)})
    finally:
        fgb.unlink(missing_ok=True)
    return cols


def distribution(con, col: str, limit: int | None = None) -> list[list]:
    q = (f"SELECT {ident(col)}, count(*) FROM layer GROUP BY 1 ORDER BY 2 DESC, 1 NULLS LAST"
         + (f" LIMIT {limit}" if limit else ""))
    return [[v, n] for v, n in con.execute(q).fetchall()]


def numeric(con, col: str) -> dict:
    q, pos, zero, miss = con.execute(
        f"SELECT quantile_cont({ident(col)}, [0.1, 0.25, 0.5, 0.75, 0.9, 0.99]) "
        f"FILTER (WHERE {ident(col)} > 0), count(*) FILTER (WHERE {ident(col)} > 0), "
        f"count(*) FILTER (WHERE {ident(col)} = 0), "
        f"count(*) FILTER (WHERE {ident(col)} = -999 OR {ident(col)} IS NULL) FROM layer").fetchone()
    return {"quantiles": q, "positive": pos, "zero": zero, "missing": miss}


MISSING_DATES = ("1900-01-01", "1899-12-30")


def column_fill(con, table: str) -> dict[str, int]:
    """Rows with a real value in each attribute column: not null and not one
    of OGIM's missing-value codes (`N/A`, -999, the 1900-01-01 date, and the
    1899-12-30 spreadsheet zero date)."""
    cols = [(c, t) for c, t, *_ in con.execute(f"DESCRIBE {table}").fetchall()
            if c not in ("geometry", "bbox")]
    parts = []
    for c, t in cols:
        q = ident(c)
        if t == "VARCHAR":
            cond = f"{q} IS NOT NULL AND {q} NOT IN ('N/A', {', '.join(map(lit, MISSING_DATES))})"
        elif t in ("BOOLEAN",) or t.startswith("STRUCT"):
            cond = f"{q} IS NOT NULL"
        else:
            cond = f"{q} IS NOT NULL AND {q} <> -999"
        parts.append(f"count(*) FILTER (WHERE {cond})")
    row = con.execute(f"SELECT {', '.join(parts)} FROM {table}").fetchone()
    return {c: n for (c, _t), n in zip(cols, row)}


TOP_COLUMNS = ("FAC_TYPE", "OGIM_STATUS", "COMMODITY", "STATE_PROV", "OPERATOR", "DRILL_TYPE",
               "RESERVOIR_TYPE", "PIPE_MATERIAL")


def top_values(con, table: str, k: int = 6) -> dict[str, list]:
    """The most common real values (not `N/A`) of the descriptive columns,
    for the agent guides."""
    names = {c for c, *_ in con.execute(f"DESCRIBE {table}").fetchall()}
    return {c: [[v, n] for v, n in con.execute(
        f"SELECT {ident(c)}, count(*) FROM {table} WHERE {ident(c)} IS NOT NULL AND "
        f"{ident(c)} <> 'N/A' GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT {k}").fetchall()]
        for c in TOP_COLUMNS if c in names}


def build_one(con, src: Path, layer: str, info: dict, out: Path, threads: int) -> dict:
    spec = ogim.LAYERS[layer]
    cid = spec["id"]
    # DuckDB spatial's ST_Read returns some features twice when a layer's
    # fids have gaps (the production layer: 870,921 rows, fids up to
    # 871,458, 871,458 rows read). Read with the fid, prove that rows sharing
    # a fid are identical, keep one of each, and check the count against
    # SQLite's below. `fid` is the GeoPackage's row id, not an OGIM attribute
    # (OGIM_ID is the key), so it is dropped after.
    g = ident(info["geometry_column"])
    con.execute(f"CREATE OR REPLACE TABLE raw AS SELECT * FROM ST_Read({lit(src)}, layer={lit(layer)})")
    n_read, n_fid = con.execute("SELECT count(*), count(DISTINCT fid) FROM raw").fetchone()
    if n_read != n_fid:
        n_rows = con.execute(f"SELECT count(*) FROM (SELECT DISTINCT * EXCLUDE ({g}), "
                             f"ST_AsWKB({g}) FROM raw)").fetchone()[0]
        check(n_rows == n_fid, f"{cid}: the reader returned {n_read} rows for {n_fid} fids, and "
                               f"rows sharing a fid differ ({n_rows} distinct rows)")
    con.execute(f"CREATE OR REPLACE TABLE layer AS SELECT * EXCLUDE ({g}, fid), {g} AS geometry "
                "FROM (SELECT DISTINCT ON (fid) * FROM raw ORDER BY fid)")
    con.execute("DROP TABLE raw")
    cols = con.execute("DESCRIBE layer").fetchall()
    names = {r[0] for r in cols}
    unknown = [c for c, *_ in cols if c not in ogim.COLUMNS and c not in ("geometry",)]
    check(not unknown, f"{cid}: columns {unknown} have no description in tools/ogim.py COLUMNS")
    n, bad, ids, nulls = con.execute(
        "SELECT count(*), count(*) FILTER (WHERE geometry IS NULL OR ST_IsEmpty(geometry)), "
        "count(DISTINCT OGIM_ID), count(*) FILTER (WHERE OGIM_ID IS NULL) FROM layer").fetchone()
    check(n == info["rows"], f"{cid}: {n} rows read, the GeoPackage table has {info['rows']}")
    check(nulls == 0 and ids == n, f"{cid}: OGIM_ID is null in {nulls} rows or repeats "
                                   f"({ids} distinct in {n} rows)")
    cats = distribution(con, "CATEGORY")
    report_extra = {}
    if "LATITUDE" in {r[0] for r in cols}:
        # How far LATITUDE/LONGITUDE sit from the geometry (points: from the
        # point; polygons: from the polygon), in degrees.
        report_extra["latlon_offset_max_deg"] = con.execute(
            "SELECT max(ST_Distance(ST_Point(LONGITUDE, LATITUDE), geometry)) FROM layer").fetchone()[0]
    check([c for c, _n in cats] == [spec["category"]],
          f"{cid}: CATEGORY values {cats}, expected only {spec['category']!r}")
    d = out / cid
    d.mkdir(parents=True, exist_ok=True)
    pq = d / f"{cid}.parquet"
    bbox, gtypes = write_geoparquet(con, pq, n)
    check(set(gtypes) <= set(spec["geometry_types"]),
          f"{cid}: geometry types {gtypes}, expected within {spec['geometry_types']}")
    report: dict = {
        "layer": layer,
        "rows": n,
        # Extra copies ST_Read returned and the build dropped (see above).
        "reader_duplicates": n_read - n_fid,
        "empty_geometries": bad,
        "bbox": bbox,
        "geometry_types": gtypes,
        "row_hash": table_hash(con, pq),
        "columns": [[r[0], r[1]] for r in con.execute(
            f"DESCRIBE SELECT * FROM read_parquet({lit(pq)})").fetchall()],
        "gpkg_last_change": info["last_change"],
        "countries": con.execute("SELECT count(DISTINCT COUNTRY) FROM layer").fetchone()[0],
        "top_countries": distribution(con, "COUNTRY", 15),
        # SRC_DATE is text (YYYY-MM-DD) in the GeoPackage: earliest real
        # date, latest, and rows with the missing code or none.
        "src_date": list(con.execute(
            "SELECT min(SRC_DATE) FILTER (WHERE SRC_DATE > '1900-01-01'), "
            "max(SRC_DATE), count(*) FILTER (WHERE SRC_DATE <= '1900-01-01' "
            "OR SRC_DATE IS NULL) FROM layer").fetchone()) if "SRC_DATE" in names else None,
        "sources": con.execute("SELECT count(DISTINCT SRC_REF_ID) FROM layer").fetchone()[0],
        "distributions": {c: distribution(con, c, 60) for c in spec.get("profile", [])
                          if c in {r[0] for r in cols}},
        **report_extra,
        # SRC_DATE by year, for the source-age styles and the README.
        "src_years": [[y, k] for y, k in con.execute(
            "SELECT substr(SRC_DATE, 1, 4), count(*) FROM layer GROUP BY 1 ORDER BY 1").fetchall()]
        if "SRC_DATE" in names else [],
        # Quantiles of the values above zero (the -999 missing code and
        # zeros excluded) and the count of each, for the numeric styles.
        "numeric": {c: numeric(con, c) for c in ogim.NUMERIC_STYLED if c in names},
        "filled": column_fill(con, "layer"),
        "top_values": top_values(con, "layer"),
    }
    # Rows in each class of each classed style; an empty class stops the
    # build (its legend entry would describe nothing).
    for sid in spec["styles"]:
        if sid in ogim.STEPS:
            st = ogim.STEPS[sid]
            cases = " ".join(f"WHEN v < {b} THEN {i}" for i, b in enumerate(st["breaks"]))
            rows = dict(con.execute(
                f"SELECT CASE WHEN {st['missing']} THEN -1 {cases} ELSE {len(st['breaks'])} END "
                f"AS k, count(*) FROM (SELECT *, {st['sql']} AS v FROM layer) GROUP BY 1").fetchall())
            counts = {"missing": rows.get(-1, 0),
                      "classes": [rows.get(i, 0) for i in range(len(st["breaks"]) + 1)]}
            check(all(counts["classes"]), f"{cid}: style {sid} has an empty class: {counts}; "
                                          "change its breaks in tools/ogim.py STEPS")
            report.setdefault("step_counts", {})[sid] = counts
        else:
            col = ogim.MATCHES[sid]["column"]
            report.setdefault("match", {})[col] = distribution(con, col)
    for c in spec.get("styled", []):
        values = {v for v, _n in distribution(con, c)}
        report.setdefault("styled", {})[c] = sorted(str(v) for v in values if v is not None)
        missing = sorted(str(v) for v in values
                         if v is not None and ogim.colour_for(c, v, cid) is None)
        check(not missing, f"{cid}: {c} values {missing} have no colour in tools/ogim.py PALETTES")
    if "length_km" in spec.get("measures", []):
        report["length_km"] = con.execute(
            "SELECT round(sum(ST_Length_Spheroid(geometry)) / 1000) FROM layer").fetchone()[0]
    # Quiet when it passes; on a failure, show which check failed before the
    # staging directory is removed.
    gpio = subprocess.run(["gpio", "check", "all", str(pq)], capture_output=True, text=True)
    if gpio.returncode != 0:
        print(gpio.stdout, gpio.stderr, sep="\n", file=sys.stderr)
        raise SystemExit(f"guard failed: {cid}: gpio check all failed on the GeoParquet")
    report["tile_columns"] = tile(con, pq, d / f"{cid}.pmtiles", cid, spec, threads)
    report["tippecanoe"] = ogim.tippecanoe_args(spec["kind"])
    con.execute("DROP TABLE layer")
    return report


def build_catalog(con, src: Path, info: dict, out: Path) -> dict:
    """The Data_Catalog table: no geometry (every geom is null), so plain
    Parquet, rows in SRC_ID order, every column copied unchanged."""
    cid = ogim.CATALOG_ID
    con.execute(f"CREATE OR REPLACE TABLE cat AS SELECT * EXCLUDE ({ident(info['geometry_column'])}, fid) "
                f"FROM ST_Read({lit(src)}, layer={lit(ogim.CATALOG_LAYER)})")
    geoms = con.execute(f"SELECT count({ident(info['geometry_column'])}) "
                        f"FROM ST_Read({lit(src)}, layer={lit(ogim.CATALOG_LAYER)})").fetchone()[0]
    check(geoms == 0, f"{cid}: {geoms} sources now carry a geometry; review the layout")
    cols = con.execute("DESCRIBE cat").fetchall()
    unknown = [c for c, *_ in cols if c not in ogim.COLUMNS]
    check(not unknown, f"{cid}: columns {unknown} have no description in tools/ogim.py COLUMNS")
    n, ids = con.execute("SELECT count(*), count(DISTINCT SRC_ID) FROM cat").fetchone()
    check(n == info["rows"], f"{cid}: {n} rows read, the GeoPackage table has {info['rows']}")
    check(ids == n, f"{cid}: SRC_ID repeats ({ids} distinct in {n} rows)")
    d = out / cid
    d.mkdir(parents=True, exist_ok=True)
    pq = d / f"{cid}.parquet"
    con.execute(f"COPY (SELECT * FROM cat ORDER BY SRC_ID) TO {lit(pq)} "
                "(FORMAT parquet, COMPRESSION zstd)")
    report = {
        "layer": ogim.CATALOG_LAYER,
        "rows": n,
        "row_hash": con.execute(f"SELECT sum(hash(t)::HUGEINT)::VARCHAR || ':' || count(*) "
                                f"FROM read_parquet({lit(pq)}) t").fetchone()[0],
        "columns": [[r[0], r[1]] for r in con.execute(
            f"DESCRIBE SELECT * FROM read_parquet({lit(pq)})").fetchall()],
        "gpkg_last_change": info["last_change"],
        "distributions": {c: [[v, k] for v, k in con.execute(
            f"SELECT {ident(c)}, count(*) FROM cat GROUP BY 1 ORDER BY 2 DESC, 1").fetchall()]
            for c in ("SRC_TYPE", "UPDATE_FREQ", "SRC_YEAR")},
    }
    con.execute("DROP TABLE cat")
    return report


def source_tables(con, staging: Path, report: dict) -> None:
    """Per collection: its records by source, from SRC_REF_ID joined to the
    Data_Catalog (an id list such as '3,4' names every source in it), with the
    range of SRC_DATE. The READMEs print it as "the source and date of each
    layer"."""
    cat = staging / ogim.CATALOG_ID / f"{ogim.CATALOG_ID}.parquet"
    for cid in ogim.COLLECTION_IDS:
        if cid == ogim.CATALOG_ID:
            continue
        pq = staging / cid / f"{cid}.parquet"
        has_date = "SRC_DATE" in {c for c, _t in report["collections"][cid]["columns"]}
        date = "SRC_DATE" if has_date else "NULL"
        rows = con.execute(f"""
            WITH r AS (SELECT CAST(SRC_REF_ID AS VARCHAR) AS ids, min({date}) AS d0,
                              max({date}) AS d1, count(*) AS n
                       FROM read_parquet({lit(pq)}) GROUP BY 1),
                 x AS (SELECT ids, d0, d1, n, TRY_CAST(trim(unnest(string_split(ids, ','))) AS INTEGER) AS id
                       FROM r)
            SELECT ids, any_value(d0), any_value(d1), any_value(n),
                   string_agg(coalesce(c.SRC_NAME, '(source ' || x.id || ' not in the catalog)')
                              || coalesce(' (' || c.SRC_YEAR || ')', ''), '; ' ORDER BY x.id)
            FROM x LEFT JOIN read_parquet({lit(cat)}) c ON c.SRC_ID = x.id
            GROUP BY ids ORDER BY 4 DESC, 1""").fetchall()
        missing = con.execute(f"""
            SELECT count(*) FROM (SELECT DISTINCT TRY_CAST(trim(unnest(string_split(
                CAST(SRC_REF_ID AS VARCHAR), ','))) AS INTEGER) AS id FROM read_parquet({lit(pq)})) x
            WHERE id IS NULL OR id NOT IN (SELECT SRC_ID FROM read_parquet({lit(cat)}))""").fetchone()[0]
        report["collections"][cid]["sources_table"] = [list(r) for r in rows]
        report["collections"][cid]["source_ids_not_in_catalog"] = missing


@contextlib.contextmanager
def locked(work: Path):
    """One build at a time, for its whole run. tools/upload_data.py holds the
    same lock shared, so it never reads a tree being promoted."""
    work.mkdir(parents=True, exist_ok=True)
    with (work / LOCK).open("a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def run(work: Path, upstream: dict, fresh: bool = False, report_path: Path = REPORT,
        memory: str = "24GB", threads: int = 16, drop_source: bool = False,
        src: Path | None = None) -> dict:
    """Download and build every layer of the version `upstream` records, then
    promote them and write the report. The caller holds locked(work)."""
    src = src or fetch(work, upstream, fresh)
    layers = gpkg_layers(src)
    known = set(ogim.LAYERS) | {ogim.CATALOG_LAYER}
    new = sorted(set(layers) - known)
    gone = sorted(known - set(layers))
    check(not new and not gone, f"the GeoPackage's layers changed: new {new}, gone {gone}. "
                                "A new layer needs a data review and a description in "
                                "tools/ogim.py LAYERS before it is mirrored.")
    publish = work / "publish"
    con = connect(memory, threads)
    staging = Path(tempfile.mkdtemp(prefix=".build-", dir=work))
    report: dict = {"record_id": upstream["record_id"], "version": upstream["version"],
                    "source": {"key": upstream["file"]["key"], "size": src.stat().st_size,
                               "md5": upstream["file"]["md5"], "sha256": sha256(src)},
                    "collections": {}}
    try:
        for layer in ogim.LAYERS:
            info = layers[layer]
            cid = ogim.LAYERS[layer]["id"]
            print(f"== {cid} from layer {layer} ({info['rows']:,} rows)", flush=True)
            t0 = time.time()
            report["collections"][cid] = build_one(con, src, layer, info, staging, threads)
            print(f"   ok {cid} in {time.time() - t0:.0f} s", flush=True)
        print(f"== {ogim.CATALOG_ID} from layer {ogim.CATALOG_LAYER}", flush=True)
        report["collections"][ogim.CATALOG_ID] = build_catalog(
            con, src, layers[ogim.CATALOG_LAYER], staging)
        source_tables(con, staging, report)
        con.close()
        if drop_source:
            src.unlink()
        fd, tmp_name = tempfile.mkstemp(prefix=".build_report-", suffix=".json",
                                        dir=report_path.parent)
        tmp_report = Path(tmp_name)
        try:
            with open(fd, "w") as fh:
                fh.write(json.dumps(report, indent=1, sort_keys=True, default=str) + "\n")
            publish.mkdir(parents=True, exist_ok=True)
            (publish / INCOMPLETE).write_text("promotion in progress\n")
            for cid in ogim.COLLECTION_IDS:
                for f in sorted((staging / cid).rglob("*")):
                    if f.is_file():
                        dest = publish / cid / f.relative_to(staging / cid)
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        f.replace(dest)
            tmp_report.replace(report_path)
            (publish / INCOMPLETE).unlink()
        finally:
            tmp_report.unlink(missing_ok=True)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--work", type=Path, required=True, help="work dir (holds src/ and publish/)")
    ap.add_argument("--fresh", action="store_true", help="download again even if cached")
    ap.add_argument("--memory", default="24GB", help="DuckDB memory limit")
    ap.add_argument("--threads", type=int, default=16)
    ap.add_argument("--src", type=Path, help="a local copy of the pinned GeoPackage (MD5-checked)")
    args = ap.parse_args()
    upstream = json.loads(UPSTREAM.read_text())
    work = args.work.resolve()
    src = None
    if args.src:
        src = args.src.resolve()
        f = upstream["file"]
        if src.stat().st_size != f["size"] or md5(src) != f["md5"]:
            raise SystemExit(f"{src} is not {f['key']} (size or md5 differ)")
    with locked(work):
        run(work, upstream, args.fresh, memory=args.memory, threads=args.threads, src=src)
    print(f"wrote {REPORT}")


if __name__ == "__main__":
    main()
