#!/usr/bin/env python3
"""Write the STAC metadata, styles and READMEs under catalog/.

    python3 tools/make_catalog.py [--data-dir ../ogim-work/publish]

Inputs:
  tools/ogim.py             facts about OGIM, the layers, columns and styles
  tools/upstream.json       the Zenodo version mirrored, and the last check
  tools/build_report.json   what the last build measured
  tools/archives.json       earlier versions tools/sync.py archived
  docs/*.sha256             size and sha256 of EDF's v2.7 README (a metadata asset)
  <data-dir>/<id>/...       the built files, for file:size and file:checksum.
                            Without --data-dir the sizes and checksums already
                            in the JSON are kept.

Generated, never hand-edited: catalog.json, every collection.json, every
styles/*.json, every README.md and every collection's AGENTS.md (its traps
come from tools/ogim.py AGENT_NOTES). The root catalog/AGENTS.md is
hand-written and this script never touches it. Running it twice changes
nothing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ogim  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "catalog"
SLUG = "ogim"
PUBLIC = f"https://data.source.coop/portolan-mirrors/{SLUG}"
HOSTING = f"https://source.coop/portolan-mirrors/{SLUG}"
REPO = f"https://github.com/portolan-mirrors/{SLUG}"
BROWSER = "https://browser.portolan-sdi.org/#/external/"
CONTACT = "nissim@radiant.earth"
ISSUE = "https://github.com/portolan-sdi/portolan-data/issues/43"
SCHEMA = "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json"
FILE_EXT = "https://stac-extensions.github.io/file/v2.1.0/schema.json"
TABLE_EXT = "https://stac-extensions.github.io/table/v1.2.0/schema.json"
WEBMAP_EXT = "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json"
SCI_EXT = "https://stac-extensions.github.io/scientific/v1.0.0/schema.json"
ROOT_TITLE = "OGIM: Oil and Gas Infrastructure Mapping database (EDF and MethaneSAT)"
CITE_TITLE = ("Omara et al. (2023), Developing a spatially explicit global oil and gas "
              "infrastructure database, Earth System Science Data")
BASEMAP_CREDIT = ("Esri World Light Gray Base basemap: Esri, HERE, Garmin, (c) OpenStreetMap "
                  "contributors, and the GIS user community")
GPKG_TYPE = "application/geopackage+sqlite3"
COMMON_KEYWORDS = ["oil and gas", "infrastructure", "methane", "OGIM", "EDF", "MethaneSAT",
                   "energy", "global"]

PROVIDERS = [
    {"name": "Environmental Defense Fund (EDF) and MethaneSAT, LLC",
     "description": ("Develop the OGIM database \"via acquisition, analysis, curation, "
                     "integration, and quality-assurance (performed at EDF) of publicly "
                     "available geospatial data sources\" (Zenodo record), and publish each "
                     "version on Zenodo under CC BY 4.0."),
     "roles": ["producer", "licensor"],
     "url": ogim.EDF_URL},
    {"name": "Portolan Mirrors",
     "description": ("Converts each layer of the OGIM GeoPackage to GeoParquet and PMTiles, "
                     "writes the documentation, styles and thumbnails, and hosts the mirror on "
                     "Source Cooperative."),
     "roles": ["processor", "host"],
     "url": REPO,
     "email": CONTACT},
]

TYPE_MAP = {"VARCHAR": "string", "INTEGER": "int32", "BIGINT": "int64", "DOUBLE": "float64",
            "FLOAT": "float32", "BOOLEAN": "boolean", "SMALLINT": "int16", "BLOB": "binary",
            "GEOMETRY": "binary", "DATE": "date", "TIMESTAMP": "timestamp"}
# Styles whose classes are magnitudes: the size grows with the class.
MAGNITUDE = {"diameter", "capacity", "flared-2025", "horsepower", "gas", "liquids-capacity"}


def multihash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def file_info(path: Path) -> dict:
    return {"file:size": path.stat().st_size, "file:checksum": multihash(path)}


def browser(url: str) -> str:
    return BROWSER + url.removeprefix("https://")


def nav_links(json_url: str, title: str) -> list[dict]:
    return [
        {"rel": "alternate", "href": browser(json_url), "type": "text/html",
         "title": f"{title} in the Portolan data browser"},
        {"rel": "vcs", "href": REPO, "type": "text/html", "title": "Source repository"},
        {"rel": "issues", "href": REPO + "/issues", "type": "text/html", "title": "Issue tracker"},
        {"rel": "about", "href": HOSTING, "type": "text/html",
         "title": "Hosting page on Source Cooperative"},
    ]


def nav_line(json_url: str) -> str:
    return (f"[Open in data browser]({browser(json_url)}) · [Source repository]({REPO}) · "
            f"[Report a problem]({REPO}/issues) · [Hosting repository]({HOSTING})")


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def write_text(path: Path, text: str) -> None:
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def record_url(up: dict) -> str:
    return f"{ogim.ZENODO}/records/{up['record_id']}"


def version_label(up: dict) -> str:
    """"Version 3.1" -> "v3.1"; Zenodo's version field is free text."""
    v = str(up["version"]).strip()
    for prefix in ("Version ", "version ", "OGIM_"):
        v = v.removeprefix(prefix)
    return v if v.startswith("v") else f"v{v}"


def kept(old_assets: dict, key: str) -> dict:
    a = old_assets.get(key, {})
    if "file:checksum" not in a:
        raise SystemExit(f"no previous checksum for {key}; pass --data-dir")
    return {k: a[k] for k in ("file:size", "file:checksum")}


def versions(cid: str, archives: dict) -> dict:
    """Earlier versions recorded by tools/sync.py in tools/archives.json."""
    out = {}
    media = {"data": "application/vnd.apache.parquet", "pmtiles": "application/vnd.pmtiles"}
    for e in archives.get("entries", []):
        if e["collection"] != cid:
            continue
        name = f"version-{e['label']}" + ("" if e["key"] == "data" else "-pmtiles")
        out[name] = {
            "href": "./" + e["to"].removeprefix(f"{cid}/"), "type": media[e["key"]],
            "title": f"Earlier version: built from OGIM {e['version']} (Zenodo record "
                     f"{e['record_id']}), replaced by a later sync",
            "description": "The file served before a sync replaced it. Never overwritten.",
            "roles": ["archive"], "file:size": e["file:size"],
            "file:checksum": e["file:checksum"]}
    return dict(sorted(out.items()))


def thumb_asset(cdir: Path, title: str) -> dict:
    if not (cdir / "thumbnail.png").exists():
        return {}
    return {"thumbnail": {"href": "./thumbnail.png", "type": "image/png",
                          "title": f"{title}: default style over a light basemap",
                          "description": "Rendered by tools/thumbnail.py from the PMTiles, "
                                         "framed to the collection's extent, drawn over the "
                                         f"{BASEMAP_CREDIT} (Esri's terms, not CC BY 4.0).",
                          "roles": ["thumbnail"], **file_info(cdir / "thumbnail.png")}}


# --- styles --------------------------------------------------------------------
def kind_of(spec: dict) -> str:
    return spec["kind"].split("-")[0]


def paint(kind: str, colour, size=None, small: bool = False) -> tuple[str, dict, dict]:
    """Layer type, paint and layout for a point, line or polygon layer. A
    small point layer (a few thousand sites over the world) draws larger
    points at low zoom, or a world view shows nothing."""
    if kind == "point":
        radius = size or (["interpolate", ["linear"], ["zoom"], 0, 2.6, 6, 3.6, 10, 5, 14, 7]
                          if small else
                          ["interpolate", ["linear"], ["zoom"], 0, 1.6, 6, 2.6, 10, 4, 14, 6])
        return "circle", {"circle-color": colour, "circle-radius": radius,
                          "circle-opacity": 0.85, "circle-stroke-color": "#ffffff",
                          "circle-stroke-width": ["interpolate", ["linear"], ["zoom"],
                                                  0, 0, 8, 0.5]}, {}
    if kind == "line":
        width = size or ["interpolate", ["linear"], ["zoom"], 0, 0.5, 6, 0.9, 10, 1.6, 14, 2.6]
        return ("line", {"line-color": colour, "line-width": width, "line-opacity": 0.85},
                {"line-cap": "round", "line-join": "round"})
    return "fill", {"fill-color": colour, "fill-opacity": 0.6}, {}


def missing_expr(st: dict) -> list:
    """The MapLibre form of a classed style's `missing` rule (ogim.STEPS)."""
    col = st["column"]
    if col == "SRC_DATE":
        return ["<=", ["coalesce", ["get", col], "1900-01-01"], "1900-01-01"]
    if col in ("AGGREGATE_QUALITY_SCORE", "BBOX_SCORE_GOOGLE"):
        return ["<", st["expr"], 0]
    return ["<=", st["expr"], 0]


def step_expr(st: dict) -> list:
    """Grey where the value is missing, else one colour per class."""
    classes = ["step", st["expr"], st["colours"][0]]
    for b, c in zip(st["breaks"], st["colours"][1:]):
        classes += [b, c]
    return ["case", missing_expr(st), ogim.GREY, classes]


def size_for(st: dict, kind: str, small: bool = False):
    """Point radius or line width that grows with the class; zoom
    interpolation must be the outermost expression. A small point layer
    starts larger, like its other styles (paint())."""
    if kind == "point":
        base, grow, lo = (3.4, 1.5, 2.6) if small else (2.5, 1.5, 1.5)
    else:
        base, grow, lo = 0.9, 0.6, 0.5
    steps = ["step", st["expr"], lo]
    for i, b in enumerate(st["breaks"]):
        steps += [b, base + grow * i]
    return ["interpolate", ["linear"], ["zoom"], 0, steps, 10, ["*", 2, steps]]


def match_values(cid: str, col: str, rep: dict) -> list[str]:
    """The values of `col` in this collection that have their own colour."""
    pal = ogim.PALETTES.get(f"{col}@{cid}") or ogim.PALETTES[col]
    return [v for v, _n in rep["collections"][cid]["match"][col] if v is not None and v in pal]


def style_doc(cid: str, sid: str, spec: dict, rep: dict) -> tuple[str, str, dict]:
    kind = kind_of(spec)
    layout: dict = {}
    if sid in ogim.STEPS:
        st = ogim.STEPS[sid]
        colour = step_expr(st)
        size = (size_for(st, kind, small=spec["kind"] == "point-small")
                if sid in MAGNITUDE and kind != "polygon" else None)
        text, title = st["text"], f"{spec['title']} {st['title']}"
    else:
        m = ogim.MATCHES[sid]
        col = m["column"]
        pal = ogim.PALETTES.get(f"{col}@{cid}") or ogim.PALETTES[col]
        colour = ["match", ["coalesce", ["get", col], "N/A"]]
        for v in match_values(cid, col, rep):
            colour += [v, pal[v]]
        colour.append(pal.get("_other") or ogim.GREY)
        size = None
        text, title = m["text"], f"{spec['title']} {m['title']}"
    ltype, p, lay = paint(kind, colour, size, small=spec["kind"] == "point-small")
    layout.update(lay)
    if kind == "point" and sid in MAGNITUDE:
        # Larger classes draw last, so small sites do not hide big ones.
        layout["circle-sort-key"] = ogim.STEPS[sid]["expr"]
    layer = {"id": cid, "type": ltype, "source": cid, "source-layer": cid, "paint": p}
    if layout:
        layer["layout"] = layout
    layers = [layer]
    if kind == "polygon":
        # An outline in the same colours keeps polygons smaller than a pixel
        # (well pads, small fields) visible at low zoom. The fill stays the
        # first layer: the data browser builds its legend from it.
        layers.append({"id": f"{cid}-outline", "type": "line", "source": cid,
                       "source-layer": cid,
                       "paint": {"line-color": colour, "line-opacity": 0.9,
                                 "line-width": ["interpolate", ["linear"], ["zoom"],
                                                0, 1.2, 8, 0.8, 12, 0.5]}})
    style = {"version": 8, "name": title,
             "metadata": {"portolan:collection": cid, "description": text},
             "sources": {cid: {"type": "vector", "url": f"pmtiles://../{cid}.pmtiles",
                               "attribution": f"{ogim.ATTRIBUTION}, CC BY 4.0"}},
             "layers": layers}
    return title, text, style


def col_type(t: str) -> str:
    if t.startswith("STRUCT"):
        return "struct"
    return TYPE_MAP[t.split("(")[0]]


def table_columns(cid: str, r: dict) -> list[dict]:
    out = []
    for name, t in r["columns"]:
        if name == "geometry":
            desc = (f"The {', '.join(r['geometry_types'])} geometry, WKB, in OGC:CRS84 "
                    "(longitude, latitude: the GeoPackage's EPSG:4326 in the order it stores), "
                    "unchanged.")
            if any(t.endswith(" Z") for t in r["geometry_types"]):
                desc += (" Some geometries carry a Z coordinate, copied as published; EDF's "
                         "README does not describe it.")
        elif name == "bbox":
            desc = ("Added by this mirror. The feature's bounding box (GeoParquet 1.1 covering), "
                    "for fast spatial filters.")
        elif name == "SRC_REF_ID" and t != "VARCHAR":
            desc = ("README: \"ID number(s) linking the record to its corresponding source in "
                    "the “Data_Catalog” table.\" An integer in this layer: one source per "
                    "record; join it to `SRC_ID` in the data-catalog collection.")
        elif cid == ogim.CATALOG_ID and name in ogim.CATALOG_COLUMNS:
            desc = ogim.CATALOG_COLUMNS[name]
        elif ogim.COLUMNS.get(name):
            desc = ogim.COLUMNS[name]
        else:
            raise SystemExit(f"{cid}: column {name} has no description in tools/ogim.py COLUMNS")
        out.append({"name": name, "type": col_type(t), "description": desc})
    return out


def common_links(cid: str, title: str, up: dict) -> list[dict]:
    url = f"{PUBLIC}/{cid}/collection.json"
    return [
        {"rel": "root", "href": "../catalog.json", "type": "application/json", "title": ROOT_TITLE},
        {"rel": "parent", "href": "../catalog.json", "type": "application/json", "title": ROOT_TITLE},
        {"rel": "self", "href": url, "type": "application/json", "title": title},
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown",
         "title": "Collection README"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown",
         "title": "Collection agent guide"},
        {"rel": "via", "href": record_url(up), "type": "text/html",
         "title": f"OGIM {version_label(up)} on Zenodo (original source)"},
        {"rel": "license", "href": ogim.LICENSE_URL, "type": "text/html", "title": ogim.LICENSE_NAME},
        {"rel": "cite-as", "href": ogim.PAPER_URL, "type": "text/html", "title": CITE_TITLE},
        {"rel": "related", "href": f"https://doi.org/{ogim.CONCEPT_DOI}", "type": "text/html",
         "title": "Every OGIM version on Zenodo (concept DOI)"},
        *nav_links(url, title),
    ]


def source_asset(up: dict, rep: dict) -> dict:
    src = rep["source"]
    return {"source": {
        "href": up["file"]["url"], "type": GPKG_TYPE,
        "title": f"{up['file']['key']}, OGIM {version_label(up)} on Zenodo",
        "description": ("The GeoPackage this collection was converted from (every layer in "
                        f"one file). Zenodo lists its MD5 as `{up['file']['md5']}`."),
        "roles": ["source"], "file:size": src["size"], "file:checksum": "1220" + src["sha256"]}}


def readme_asset() -> dict:
    size, digest = (ROOT / "docs" / "README_OGIM_v2.7_20250328.sha256").read_text().split()
    return {"documentation": {
        "href": ogim.README_V27, "type": "application/pdf",
        "title": "OGIM v2.7 README and database schema (EDF, 2025-03-28)",
        "description": ("EDF's README for OGIM v2.7, with the layer descriptions and the "
                        "column schema (Supplements 1 and 2): the newest version with a README. "
                        "v3.0 and v3.1 on Zenodo ship only the GeoPackage."),
        "roles": ["metadata"], "file:size": int(size), "file:checksum": "1220" + digest}}


def data_period(r: dict, up: dict) -> tuple[str, str]:
    """The temporal extent: the years the values describe where a layer has
    them (yearly flaring columns MMCF_<year>, the production year), else the
    range of SRC_DATE (when the sources were published), else the version's
    publication date."""
    years = sorted(int(c[5:]) for c, _t in r["columns"] if re.fullmatch(r"MMCF_\d{4}", c))
    years = years or sorted(int(y) for y, _n in r["distributions"].get("PROD_YEAR", [])
                            if isinstance(y, (int, float)) and y > 0)  # not -999 or null
    if years:
        return f"{years[0]}-01-01T00:00:00Z", f"{years[-1]}-12-31T23:59:59Z"
    d0, d1 = (r["src_date"] or [None, None])[:2]
    return f"{d0 or up['published']}T00:00:00Z", f"{d1 or up['published']}T23:59:59Z"


def collection(cid: str, spec: dict | None, rep: dict, up: dict, data_dir: Path | None,
               archives: dict) -> dict:
    r = rep["collections"][cid]
    cdir = CAT / cid
    old = (json.loads((cdir / "collection.json").read_text())
           if (cdir / "collection.json").exists() else {})
    old_assets = old.get("assets", {})
    ver = version_label(up)

    def info(key: str, name: str) -> dict:
        if data_dir is not None:
            return file_info(data_dir / cid / name)
        return kept(old_assets, key)

    if spec is None:
        title = "OGIM: data sources (Data_Catalog)"
        desc = (f"The source table of the [OGIM database]({record_url(up)}) {ver}: one row per "
                "publication or web portal EDF drew records from, with its URL, publisher, "
                "publication date, update frequency and the layers it feeds. Every record in the "
                "other collections names its source(s) in `SRC_REF_ID`; join it to `SRC_ID` here "
                "(the [catalog guide](../AGENTS.md#joining-records-to-their-sources) has the "
                "query). Plain Parquet: the GeoPackage "
                "table has no geometry. CC BY 4.0.")
        assets = {
            "data": {"href": f"./{cid}.parquet", "type": "application/vnd.apache.parquet",
                     "title": f"{title}, Parquet", "roles": ["data"],
                     "description": "Every row and column of the GeoPackage's Data_Catalog table.",
                     **info("data", f"{cid}.parquet"), "table:row_count": r["rows"]},
            **source_asset(up, rep), **readme_asset(), **versions(cid, archives)}
        years = [y for y, _n in r["distributions"]["SRC_YEAR"] if y]
        extent = {"spatial": {"bbox": [[-180.0, -90.0, 180.0, 90.0]]},
                  "temporal": {"interval": [[f"{min(years)}-01-01T00:00:00Z",
                                             f"{max(years)}-12-31T23:59:59Z"]]}}
        links = common_links(cid, title, up)
        keywords = COMMON_KEYWORDS + ["data sources", "provenance"]
    else:
        t = spec["title"]
        # Lower-case the first letter unless it starts an acronym ("LNG").
        title = f"OGIM: {t[0].lower() + t[1:] if t[1:2].islower() else t}"
        what = f"EDF's description of the layer: \"{spec['what']}\" " if spec["what"] else ""
        desc = (f"{what}The layer `{r['layer']}` of the [OGIM database]({record_url(up)}) "
                f"{ver}, by EDF and MethaneSAT, as GeoParquet with PMTiles. Every attribute is "
                "kept as published, including OGIM's missing-value codes (`N/A`, -999, "
                "1900-01-01). CC BY 4.0. Read the [agent guide](AGENTS.md) before you query.")
        style_assets = {}
        for sid in spec["styles"]:
            stitle, sdesc, style = style_doc(cid, sid, spec, rep)
            path = cdir / "styles" / f"{sid}.json"
            dump(path, style)
            roles = ["style", "default"] if sid == spec["default"] else ["style"]
            style_assets[f"style-{sid}"] = {
                "href": f"./styles/{sid}.json", "type": "application/vnd.mapbox.style+json",
                "title": stitle, "description": sdesc, "roles": roles, **file_info(path)}
        pm_title = f"{title}, PMTiles (layer: {cid})"
        tz = r["tippecanoe"]
        maxz = next(a for a in tz if a.startswith("-z"))[2:]
        dropping = "--drop-densest-as-needed" in tz
        pm_desc = (f"Vector tiles, zoom 0 to {maxz}, for the styles below. "
                   + ("At low zooms tippecanoe drops the densest features to keep tiles small; "
                      f"at zoom {maxz} (deeper where it had to extend the zooms) every feature "
                      "is present. " if dropping else "Every feature is in every zoom. ")
                   + "Carries " + ", ".join(f"`{c}`" for c in r["tile_columns"]) + ".")
        assets = {
            "data": {"href": f"./{cid}.parquet", "type": "application/vnd.apache.parquet",
                     "title": f"{title}, GeoParquet (every source column)",
                     "description": "Every record and attribute of the GeoPackage layer, rows in "
                                    "Hilbert order, with a bbox covering column.",
                     "roles": ["data"], **info("data", f"{cid}.parquet"),
                     "table:primary_geometry": "geometry", "table:row_count": r["rows"]},
            "pmtiles": {"href": f"./{cid}.pmtiles", "type": "application/vnd.pmtiles",
                        "title": pm_title, "description": pm_desc, "roles": ["visual"],
                        **info("pmtiles", f"{cid}.pmtiles"), "pmtiles:layers": [cid]},
            **style_assets,
            **thumb_asset(cdir, title),
            **source_asset(up, rep),
            **readme_asset(),
            **versions(cid, archives),
        }
        when0, when1 = data_period(r, up)
        extent = {"spatial": {"bbox": [r["bbox"]]}, "temporal": {"interval": [[when0, when1]]}}
        links = common_links(cid, title, up) + [
            {"rel": "pmtiles", "href": f"./{cid}.pmtiles", "type": "application/vnd.pmtiles",
             "title": pm_title, "pmtiles:layers": [cid]}]
        keywords = COMMON_KEYWORDS + [spec["title"].split(" (")[0].lower()]
    coll = {
        "type": "Collection",
        "stac_version": "1.1.0",
        "stac_extensions": ([SCHEMA, FILE_EXT, TABLE_EXT, SCI_EXT] if spec is None
                            else [SCHEMA, FILE_EXT, TABLE_EXT, WEBMAP_EXT, SCI_EXT]),
        "id": cid,
        "title": title,
        "description": desc,
        "license": ogim.LICENSE_ID,
        "keywords": keywords,
        "providers": PROVIDERS,
        "attribution": ogim.ATTRIBUTION,
        "sci:doi": ogim.PAPER_DOI,
        "sci:citation": ogim.CITATION_2023,
        "sci:publications": [{"citation": ogim.CITATION_V3}],
        "extent": extent,
        "updated": up["synced"],
        "ogim:version": up["version"],
        "ogim:zenodo_record": up["record_id"],
        "ogim:zenodo_doi": up["doi"],
        "ogim:published": up["published"],
        "ogim:layer": r["layer"],
        "assets": assets,
        "links": links,
        "table:columns": table_columns(cid, r),
        "table:row_count": r["rows"],
    }
    dump(cdir / "collection.json", coll)
    return coll


# --- READMEs -------------------------------------------------------------------
def provenance(cid: str, r: dict, rep: dict, up: dict) -> str:
    conv = ("." if cid == ogim.CATALOG_ID
            else "; geometry unchanged; rows in Hilbert order; PMTiles by tippecanoe.")
    return (f"- Source: [`{up['file']['key']}`]({up['file']['url']}), layer `{r['layer']}`, from "
            f"[OGIM {version_label(up)} on Zenodo]({record_url(up)}) (DOI "
            f"[{up['doi']}](https://doi.org/{up['doi']}), published {up['published']}). Zenodo "
            f"MD5 `{up['file']['md5']}`, sha256 `{rep['source']['sha256']}`. The layer's "
            f"GeoPackage `last_change` is {r['gpkg_last_change']}.\n"
            f"- Conversion: [`tools/build_data.py`]({REPO}/blob/main/tools/build_data.py), with "
            "DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped "
            f"(`{'SRC_ID' if cid == ogim.CATALOG_ID else 'OGIM_ID'}` is the key){conv}\n"
            f"- Metadata last regenerated: {up['checked']}. A weekly job asks Zenodo for a newer "
            f"OGIM version ([`tools/sync.py`]({REPO}/blob/main/tools/sync.py)).\n")


def sources_section(r: dict) -> str:
    rows = r.get("sources_table") or []
    if not rows:
        return ""
    body = []
    for ids, d0, d1, n, names in rows[:12]:
        when = (d0 if d0 == d1 else f"{d0} to {d1}") if d0 else "not given"
        body.append(f"| {ids} | {names} | {when} | {n:,} |")
    more = ""
    if len(rows) > 12:
        rest = sum(x[3] for x in rows[12:])
        extra = len(rows) - 12
        more = (f"\n\n{extra} more source combination{'s hold' if extra > 1 else ' holds'} "
                f"the other {rest:,} record{'s' if rest != 1 else ''}; "
                "the [catalog guide](../AGENTS.md#joining-records-to-their-sources) counts "
                "records per source.")
    gone = r.get("source_ids_not_in_catalog", 0)
    if gone:
        more += (f"\n\n{gone} of the `SRC_REF_ID` values in this layer are not in the "
                 "data-catalog table.")
    return ("## Sources and dates\n\nWhere the records come from, measured at build time: "
            "`SRC_REF_ID` joined to the [data-catalog](../data-catalog/README.md) collection, "
            "and the range of `SRC_DATE` (the publication date of the original source) in each "
            "group. A comma-separated `SRC_REF_ID` means the attributes came from several "
            "sources.\n\n"
            "| `SRC_REF_ID` | Source (`SRC_NAME`, publication year) | `SRC_DATE` | Records |\n"
            "|---|---|---|---|\n" + "\n".join(body) + more + "\n")


def styles_section(coll: dict) -> str:
    rows = "\n".join(f"| {a['title']}{' (default)' if 'default' in a['roles'] else ''} | "
                     f"{a['description']} |"
                     for k, a in coll["assets"].items() if k.startswith("style-"))
    if not rows:
        return ""
    return ("## Styles\n\n| Style | What it shows |\n|---|---|\n" + rows +
            "\n\nThe data browser draws a legend only for polygon layers; the point and line "
            "styles are described here.\n")


def columns_table(coll: dict, core: list[str] | None = None) -> str:
    """The schema table. With `core`, the shared columns are named in one
    line that links to the root README's description of them, and only this
    layer's own columns get a row."""
    core = core or []

    def is_shared(c: dict) -> bool:
        # Shared only when this layer's description is the shared one: an
        # integer SRC_REF_ID, say, keeps its own row.
        return c["name"] in core and c["description"] == ogim.COLUMNS.get(c["name"])
    shared = [c["name"] for c in coll["table:columns"] if is_shared(c)]
    rows = ["| Column | Type | Description |", "|---|---|---|"]
    for c in coll["table:columns"]:
        if not is_shared(c):
            rows.append(f"| `{c['name']}` | {c['type']} | {c['description']} |")
    head = ""
    if shared:
        head = ("Shared with the other layers, described in the root README's "
                "[core columns](../README.md#core-columns): "
                + ", ".join(f"`{c}`" for c in shared) + ". This layer's own columns:\n\n")
    return head + "\n".join(rows)


def coverage(cid: str, r: dict) -> str:
    if cid == ogim.CATALOG_ID:
        types = ", ".join(f"`{v}` ({n})" for v, n in r["distributions"]["SRC_TYPE"])
        return (f"This version lists **{r['rows']:,} sources** (`table:row_count`). By type "
                f"(`SRC_TYPE`): {types}.\n")
    n = r["countries"]
    top = ", ".join(f"{c} ({k:,})" for c, k in r["top_countries"][:8])
    where = (f"in {n} values of `COUNTRY`; the most are in {top}" if n > 8
             else f"in {n} value{'s' if n > 1 else ''} of `COUNTRY`: {top}")
    d = r["src_date"]
    if d:
        dates = f" Source dates (`SRC_DATE`) run from {d[0]} to {d[1]}"
        dates += f"; {d[2]:,} records carry the missing-date code." if d[2] else "."
    else:
        dates = " This layer has no `SRC_DATE` column."
    off = r.get("latlon_offset_max_deg")
    if off is None:
        offset = ""
    elif off == 0:
        offset = (" Every `LATITUDE`/`LONGITUDE` pair lies on the geometry (measured: distance "
                  "0).")
    else:
        offset = (f" `LATITUDE` and `LONGITUDE` sit at most {off:.6f} degrees from the "
                  "geometry.")
    return (f"This version has **{r['rows']:,} records** (`table:row_count`) {where}.{dates}"
            f"{offset}\n")


def quickstart(cid: str, data: str) -> str:
    if cid == ogim.CATALOG_ID:
        return f"""```sql
SELECT SRC_ID, SRC_NAME, SRC_YEAR, UPDATE_FREQ, SRC_URL
FROM read_parquet('{data}')
ORDER BY SRC_ID
LIMIT 5;
```"""
    return f"""```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('{data}')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 5;
```"""


def collection_readme(cid: str, spec: dict | None, coll: dict, rep: dict, up: dict) -> str:
    r = rep["collections"][cid]
    url = f"{PUBLIC}/{cid}/collection.json"
    data = f"{PUBLIC}/{cid}/{cid}.parquet"
    files = [f"| {'Parquet' if spec is None else 'GeoParquet'} | [`{cid}.parquet`]({data}) |"]
    if spec is not None:
        files.append(f"| PMTiles | [`{cid}.pmtiles`]({PUBLIC}/{cid}/{cid}.pmtiles) |")
    files.append(f"| Source GeoPackage (every layer) | [`{up['file']['key']}`]({up['file']['url']}) |")
    files.append(f"| EDF's v2.7 README and schema | [PDF]({ogim.README_V27}) |")
    styles = styles_section(coll)
    return f"""# {coll['title']}

{nav_line(url)}

{coll['description']}

## What the data shows

{coverage(cid, r)}
{sources_section(r)}
## Quickstart

DuckDB, straight from the bucket. More recipes, and the quirks a query will hit, are in the
[agent guide](AGENTS.md).

{quickstart(cid, data)}

## Files

| Asset | File |
|---|---|
{chr(10).join(files)}
{chr(10) + styles if styles else ''}
## Schema

{columns_table(coll, core_columns(rep) if spec is not None else None)}

## Provenance

{provenance(cid, r, rep, up)}
## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
"""


SCORE_COLUMNS = ("ATTRIBUTE_SCORE", "DATA_SOURCE_SCORE", "UPDATE_FREQUENCY_SCORE",
                 "AGGREGATE_QUALITY_SCORE")


def core_columns(rep: dict) -> list[str]:
    """Attribute columns most map layers share (11 or more of the 18), in
    the order of the wells layer; the root README describes them once."""
    maps = [v for c, v in rep["collections"].items() if c != ogim.CATALOG_ID]
    n = {}
    for v in maps:
        for c, _t in v["columns"]:
            n[c] = n.get(c, 0) + 1
    order = [c for v in maps for c, _t in v["columns"]]
    return [c for c in dict.fromkeys(order) if n[c] >= 11 and c not in ("geometry", "bbox")]


def fill_table(cid: str, r: dict, core: list[str]) -> str:
    """How often each column holds a real value, for the columns where it
    matters: everything not in the core set, plus the core columns that are
    often missing."""
    filled, n = r.get("filled") or {}, r["rows"]
    rows = []
    for c, _t in r["columns"]:
        if c not in filled:
            continue
        k = filled[c]
        if k == n and (c in core or c in SCORE_COLUMNS):
            continue  # complete shared columns are not listed
        share = 100 * k / n
        pct = ">99%" if 99 < share < 100 else ("<1%" if 0 < share < 1 else f"{share:.0f}%")
        rows.append(f"| `{c}` | {k:,} | {pct} |")
    if not rows:
        return ""
    return ("Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at "
            "build time. Columns not listed are filled in every row.\n\n"
            "| Column | Rows with a value | Share |\n|---|---|---|\n" + "\n".join(rows) + "\n")


def own_recipe(cid: str, r: dict, data: str) -> str:
    names = {c for c, _t in r["columns"]}
    m = ogim.MEASURE.get(cid)
    if m:
        unit = {"PIPE_LENGTH_KM": "km", "AREA_KM2": "km2"}.get(m, "")
        total = f"total_{unit}" if unit else f"total_{m.lower()}"
        g = ogim.MEASURE_GROUP.get(cid, "COUNTRY")
        return f"""`{m}` by `{g}`, counting only rows that have a value (-999 is missing):

```sql
SELECT {g},
       count(*) AS records,
       count(*) FILTER (WHERE {m} >= 0) AS with_value,
       round(sum({m}) FILTER (WHERE {m} >= 0)) AS {total}
FROM read_parquet('{data}')
GROUP BY {g}
ORDER BY {total} DESC NULLS LAST
LIMIT 10;
```
"""
    if cid == "wells":
        return f"""Wells spudded per year in Alberta, skipping the missing date:

```sql
SELECT substr(SPUD_DATE, 1, 4) AS spud_year, count(*) AS wells
FROM read_parquet('{data}')
WHERE STATE_PROV = 'ALBERTA' AND SPUD_DATE > '1900-01-01'
GROUP BY spud_year
ORDER BY spud_year DESC
LIMIT 10;
```
"""
    if cid == "ml-well-pads":
        return f"""Pad area on the ellipsoid, by country and score class:

```sql
INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;
SELECT COUNTRY, BBOX_SCORE_GOOGLE >= 0.9 AS high_score, count(*) AS pads,
       round(median(ST_Area_Spheroid(geometry))) AS median_m2
FROM read_parquet('{data}')
GROUP BY ALL
ORDER BY COUNTRY, high_score;
```
"""
    if cid == ogim.CATALOG_ID:
        return f"""Which sources feed the wells layer, with their update frequency:

```sql
SELECT SRC_ID, SRC_NAME, SRC_TYPE, UPDATE_FREQ, SRC_YEAR, SRC_URL
FROM read_parquet('{data}')
WHERE HAS_WELLS = 1
ORDER BY SRC_ID;
```
"""
    group = "FAC_TYPE, OGIM_STATUS" if {"FAC_TYPE", "OGIM_STATUS"} <= names else "COUNTRY"
    return f"""Records by facility type and status, as the sources describe them:

```sql
SELECT {group}, count(*) AS records
FROM read_parquet('{data}')
GROUP BY ALL
ORDER BY records DESC
LIMIT 15;
```
"""


TOP_LABELS = {"FAC_TYPE": "facility types (`FAC_TYPE`)", "OGIM_STATUS": "statuses (`OGIM_STATUS`)",
              "COMMODITY": "commodities (`COMMODITY`)", "STATE_PROV": "states or provinces "
              "(`STATE_PROV`)", "OPERATOR": "operators (`OPERATOR`, as the sources spell them)",
              "DRILL_TYPE": "drilling directions (`DRILL_TYPE`)",
              "RESERVOIR_TYPE": "reservoir types (`RESERVOIR_TYPE`)",
              "PIPE_MATERIAL": "pipe materials (`PIPE_MATERIAL`)"}


def holds(r: dict) -> str:
    """The most common real values of the descriptive columns, measured at
    build time: what a reader filters on first."""
    lines = []
    for c, vals in (r.get("top_values") or {}).items():
        if not vals:
            continue
        lines.append(f"- Most common {TOP_LABELS[c]}: "
                     + "; ".join(f"{v} ({n:,})" for v, n in vals) + ".")
    return "\n".join(lines)


def agents_md(cid: str, spec: dict | None, coll: dict, rep: dict, up: dict) -> str:
    r = rep["collections"][cid]
    data = f"{PUBLIC}/{cid}/{cid}.parquet"
    core = core_columns(rep)
    notes = [n.replace("{url}", data) for n in ogim.AGENT_NOTES.get(cid, [])]
    if spec is not None and dict(r["columns"]).get("SRC_REF_ID") != "VARCHAR":
        notes.append("`SRC_REF_ID` is an integer here (one source per record): join it to "
                     "`SRC_ID` without splitting.")
    if spec is None:
        what = ("Plain Parquet, one row per source; `SRC_ID` is the key the other collections' "
                "`SRC_REF_ID` points to (the build checks that it is unique).")
    else:
        what = (f"{', '.join(r['geometry_types'])} in OGC:CRS84. `OGIM_ID` is the key (the "
                "build checks that it is unique).")
    related = ", ".join(f"[{c}](../{c}/AGENTS.md)" for c in ogim.RELATED.get(cid, []))
    related_line = (f"Related: {related}. They share no key with this one; match by location, "
                    "`COUNTRY` or source." if related else "")
    traps = "\n".join(f"- {n}" for n in notes)
    fills = fill_table(cid, r, core) if spec is not None else ""
    parts = [f"# Agent guide: {coll['title']}", "",
             f"Data: `{data}`. {what} The [catalog guide](../AGENTS.md) has the shared recipes "
             "and the missing-value codes.", ""]
    held = holds(r)
    if held:
        parts += ["## What the layer holds", "", held, ""]
    parts += ["## Recipe", "", own_recipe(cid, r, data)]
    if fills:
        parts += ["## What is filled in", "", fills]
    if traps:
        parts += ["## Traps", "", traps, ""]
    if related_line:
        parts += [related_line, ""]
    return "\n".join(parts)


def root(colls: list[dict], rep: dict, up: dict) -> None:
    url = f"{PUBLIC}/catalog.json"
    ver = version_label(up)
    desc = (f"Mirror of the [Oil and Gas Infrastructure Mapping (OGIM) database]({record_url(up)}) "
            f"{ver} by the Environmental Defense Fund and MethaneSAT: wells, pipelines, "
            "compressor stations, processing plants, refineries, LNG terminals and other oil and "
            "gas infrastructure compiled from public sources. One collection per GeoPackage "
            "layer, as GeoParquet with PMTiles, plus the source table. CC BY 4.0. Start with the "
            "[agent guide](AGENTS.md).")
    cat = {
        "type": "Catalog",
        "stac_version": "1.1.0",
        "stac_extensions": [SCHEMA],
        "id": SLUG,
        "title": ROOT_TITLE,
        "description": desc,
        "license": ogim.LICENSE_ID,
        "updated": up["synced"],
        "links": [
            {"rel": "root", "href": "./catalog.json", "type": "application/json", "title": ROOT_TITLE},
            {"rel": "self", "href": url, "type": "application/json", "title": ROOT_TITLE},
            {"rel": "describedby", "href": "./README.md", "type": "text/markdown",
             "title": "Catalog README"},
            {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown",
             "title": "Catalog agent guide"},
            {"rel": "icon", "href": "./_assets/icon.png", "type": "image/png",
             "title": "Pump jack and pipeline (catalog icon, not a publisher logo)"},
            {"rel": "via", "href": record_url(up), "type": "text/html",
             "title": f"OGIM {ver} on Zenodo (original source)"},
            {"rel": "license", "href": ogim.LICENSE_URL, "type": "text/html",
             "title": ogim.LICENSE_NAME},
            {"rel": "cite-as", "href": ogim.PAPER_URL, "type": "text/html", "title": CITE_TITLE},
            *[{"rel": "child", "href": f"./{c['id']}/collection.json", "type": "application/json",
               "title": c["title"]} for c in colls],
            *nav_links(url, ROOT_TITLE),
        ],
    }
    dump(CAT / "catalog.json", cat)
    rows = []
    for c in colls:
        r = rep["collections"][c["id"]]
        d = r.get("src_date")
        dates = f"{d[0]} to {d[1]}" if d else "none"
        link = browser(f"{PUBLIC}/{c['id']}/collection.json")
        name = c["title"].removeprefix("OGIM: ")
        rows.append(f"| [{name[0].upper() + name[1:]}]({link}) | `{r['layer']}` | "
                    f"{c['table:row_count']:,} | {dates} | "
                    f"[README]({c['id']}/README.md) · [agent guide]({c['id']}/AGENTS.md) |")
    maps = {c: v for c, v in rep["collections"].items() if c != ogim.CATALOG_ID}
    core_rows = "\n".join(
        f"| `{c}` | {col_type(dict(maps['wells']['columns']).get(c) or 'VARCHAR')} | "
        f"{sum(1 for v in maps.values() if c in dict(v['columns']))} of {len(maps)} | "
        f"{ogim.COLUMNS[c]} |" for c in core_columns(rep))
    pipes = rep["collections"]["pipelines"]["length_km"]
    comp = rep["collections"]["compressor-stations"]
    comp_countries = ", ".join(f"`{c}`" for c, _n in comp["top_countries"])
    readme = f"""# {ROOT_TITLE}

{nav_line(url)}

{desc}

## Collections

One per layer of the GeoPackage. The record counts and the range of `SRC_DATE` (the
publication date of each record's original source; the source table has none) were measured at
build time. Each collection's README lists its sources and their dates.

| Collection | GeoPackage layer | Records | `SRC_DATE` range | Docs |
|---|---|---|---|---|
{chr(10).join(rows)}

The pipelines add up to about {pipes:,.0f} km (geodesic length of the geometries, measured at
build time).

## Known gaps

- **Russian compressor stations.** The 2023 article: "The current version of the publicly
  available OGIM database does not include compressor station locations for the Russian
  Federation", and future updates "may include these datasets when appropriate permissions to
  make them publicly accessible are obtained". In {ver} the compressor-stations layer holds
  stations in {len(comp['top_countries'])} countries only: {comp_countries}.
- **Reporting gaps.** EDF's v2.7 README, on tank batteries: "many states and provinces do not
  publish locations of tank batteries; for this layer in particular, lack of tanks in O&G
  producing regions most likely implies a gap in reporting rather than the absence of
  infrastructure." Read a short country list in any collection README the same way.
- **Old sources.** The Zenodo record: "Some records may contain out-of-date information, for
  example, if a facility's status has changed since we last visited a data source." Each
  record's `SRC_DATE` says when its source was published; the collection READMEs show which
  layers rest on old sources.
- **Narrow layers.** Production covers one year in one country, and the machine-learning well
  pads cover three countries; their READMEs give the measured scope.
- **Encoding.** EDF's v2.7 README: "Various records in Argentina contain improperly encoded
  characters", due to "corrupted information in the original dataset". Values are copied as
  published.
- **Undocumented v3 columns.** {ver} adds data quality scores, production volumes, yearly flaring
  volumes and the well-pad detection columns. EDF has not published a schema for them (the v3
  article is in review); the column descriptions say what is known and what is not.

## Core columns

Most layers share these columns (each collection's README lists the ones it has, then its own).
The descriptions quote EDF's v2.7 README unless they say otherwise.

| Column | Type | In layers | Description |
|---|---|---|---|
{core_rows}

## The source

EDF publishes OGIM on Zenodo as one GeoPackage per version, all under the concept DOI
[{ogim.CONCEPT_DOI}](https://doi.org/{ogim.CONCEPT_DOI}). This mirror converts
[{ver}]({record_url(up)}) (published {up['published']}, `{up['file']['key']}`,
{up['file']['size']:,} bytes). EDF describes the database as "a global, spatially explicit, and
granular dataset of oil and gas infrastructure" (Zenodo record). The column schema is
documented in the [README of v2.7]({ogim.README_V27}), the newest version that ships one.

## License and citation

The OGIM database is licensed [CC BY 4.0]({ogim.LICENSE_URL}): the Zenodo record's licence
field is `cc-by-4.0` for this and every earlier version. This catalog's converted files, styles,
the data layer of the thumbnails and the documentation are shared under CC BY 4.0 too. The
thumbnails draw the data over the {BASEMAP_CREDIT}; that basemap is Esri's, under Esri's terms,
and not covered by CC BY 4.0.

The Zenodo record: "Please cite these papers when using this version of the database":

> {ogim.CITATION_V3}

> {ogim.CITATION_2023}

The second is given as published in Earth System Science Data; the Zenodo record cites it as
*Earth Syst. Sci. Data Discuss.* with the same DOI.

## Contact

The mirror is maintained in [{REPO.removeprefix('https://github.com/')}]({REPO}) and answers
[portolan-data#43]({ISSUE}). Report a problem in its [issue tracker]({REPO}/issues), or write to
{CONTACT}. Questions about the data itself go to EDF: the Zenodo record names Mark Omara as the
point of contact.
"""
    write_text(CAT / "README.md", readme)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data-dir", type=Path)
    args = ap.parse_args()
    rep = json.loads((ROOT / "tools" / "build_report.json").read_text())
    up = json.loads((ROOT / "tools" / "upstream.json").read_text())
    arch_path = ROOT / "tools" / "archives.json"
    archives = json.loads(arch_path.read_text()) if arch_path.exists() else {}
    if rep["source"]["md5"] != up["file"]["md5"]:
        raise SystemExit(f"tools/build_report.json was built from md5 {rep['source']['md5']}, "
                         f"tools/upstream.json records {up['file']['md5']}; rebuild first")
    specs = {s["id"]: s for s in ogim.LAYERS.values()}
    colls = [collection(cid, specs.get(cid), rep, up, args.data_dir, archives)
             for cid in ogim.COLLECTION_IDS]
    for c in colls:
        write_text(CAT / c["id"] / "README.md",
                   collection_readme(c["id"], specs.get(c["id"]), c, rep, up))
        write_text(CAT / c["id"] / "AGENTS.md",
                   agents_md(c["id"], specs.get(c["id"]), c, rep, up))
    root(colls, rep, up)
    print("catalog written")


if __name__ == "__main__":
    main()
