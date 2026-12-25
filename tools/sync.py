#!/usr/bin/env python3
"""Keep the mirror in step with the OGIM database on Zenodo.

EDF publishes each OGIM release as a new version of one Zenodo concept record
(tools/ogim.py CONCEPT_ID); a version's files never change after it is
published. So one API request tells whether there is anything to do: the
newest version's record id, its files (name, size, MD5) and its licence.

probe (every run: 1 Zenodo API request)
    GET /api/records/<concept>/versions/latest and compare with
    tools/upstream.json.

    same record, same file  -> exit 0, changed=false.
    licence changed         -> exit 2: the licence is checkpointed by a person.
    not exactly one .gpkg   -> exit 2: a new layout needs a reviewed catalog
                               version.
    a new version           -> changed=probe from --probe-only; the rebuild runs.

rebuild (only for a new version, or with --force)
    1. tools/build_data.py (in process, under its lock) from the new
       GeoPackage, downloaded and checked against Zenodo's MD5. Its guards stop
       the run on a new or missing layer, a column with no description, a new
       geometry type or a category value with no colour.
    2. Compare each collection's content hash (rows, geometry normalized)
       with the previous tools/build_report.json. Equal everywhere: the bucket
       keeps its files and only the record of the check changes
       (changed=metadata).
    3. For each changed collection, the current GeoParquet and PMTiles are
       recorded as an earlier version, `<collection>/versions/<label>/`, with
       the size and checksum collection.json already has, in
       tools/archives.json. tools/archive.py copies each there in the bucket,
       create-only, after checking it against that checksum, before any new
       file is uploaded.
    4. tools/make_catalog.py with the new files and the archives, then
       tools/thumbnail.py if a chiitiler server is up (the previous
       thumbnails stay when it is not), then tools/make_catalog.py again.
    5. Stage every collection's new files, hard-linked, under
       <work>/stage-data (a PMTiles rebuild is not byte-for-byte repeatable,
       and collection.json records the new checksums).

    On a failure the generated catalog files, tools/build_report.json and
    tools/upstream.json are restored, so a retry sees the same change.

    python3 tools/sync.py --probe-only
    python3 tools/sync.py --work ../ogim-work [--force] [--dry-run]

In GitHub Actions it writes `changed=` to $GITHUB_OUTPUT: `false`, `probe`
(from --probe-only: run the rebuild), `metadata` (publish and commit metadata
only) or `true` (archive, then publish data and metadata), and
`collections=` (the changed collection ids).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_data  # noqa: E402
import ogim  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "tools" / "upstream.json"
REPORT = ROOT / "tools" / "build_report.json"
CATALOG = ROOT / "catalog"
ARCHIVES = ROOT / "tools" / "archives.json"


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def api(path: str) -> dict:
    """One Zenodo API request, with a pause and retry on 429 or 403 (Zenodo
    rate-limits; Retry-After when it sends one)."""
    req = urllib.request.Request(f"{ogim.ZENODO_API}{path}",
                                 headers={"User-Agent": ogim.USER_AGENT,
                                          "Accept": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as exc:
            if exc.code not in (403, 429) or attempt == 3:
                raise
            wait = exc.headers.get("Retry-After")
            pause = int(wait) if wait and wait.isdigit() else 60 * 2 ** attempt
            print(f"Zenodo answered {exc.code}; waiting {pause} s", flush=True)
            time.sleep(pause)
    raise AssertionError("unreachable")


def describe(rec: dict) -> dict:
    """The facts of a Zenodo record this mirror depends on."""
    m = rec["metadata"]
    files = sorted(({"key": f["key"], "size": f["size"],
                     "md5": f["checksum"].removeprefix("md5:"),
                     "url": f"{ogim.ZENODO_API}/{rec['id']}/files/{f['key']}/content"}
                    for f in rec.get("files", [])), key=lambda f: f["key"])
    gpkg = [f for f in files if f["key"].lower().endswith(".gpkg")]
    return {
        "concept_id": str(rec.get("conceptrecid")),
        "record_id": rec["id"],
        "doi": rec.get("doi") or m.get("doi"),
        "version": m.get("version"),
        "title": m.get("title"),
        "published": m.get("publication_date"),
        "license": (m.get("license") or {}).get("id"),
        "files": files,
        "file": gpkg[0] if len(gpkg) == 1 else None,
        "gpkg_count": len(gpkg),
    }


def probe() -> dict:
    return describe(api(f"/{ogim.CONCEPT_ID}/versions/latest"))


def compare(old: dict, new: dict) -> dict:
    """What changed since the version built, or since the last version a
    rebuild found identical in content (`latest_seen`): a version already
    checked is not rebuilt again every week."""
    seen = old.get("latest_seen") or {}
    md5 = (new["file"] or {}).get("md5")
    return {
        "record": new["record_id"] not in (old["record_id"], seen.get("record_id")),
        "file": md5 not in (old["file"]["md5"], seen.get("md5")),
        "files": [f["key"] for f in new["files"]] != [f["key"] for f in old["files"]],
        "license": old["license"] != new["license"],
        "layout": new["gpkg_count"] != 1,
        "concept": new["concept_id"] != ogim.CONCEPT_ID,
    }


def output(**kv) -> None:
    gh = os.environ.get("GITHUB_OUTPUT")
    for k, v in kv.items():
        print(f"{k}={v}")
        if gh:
            with open(gh, "a") as f:
                f.write(f"{k}={v}\n")


def generated_files() -> list[Path]:
    """The files tools/make_catalog.py and tools/thumbnail.py write, every
    collection's AGENTS.md included. Only the root catalog/AGENTS.md is
    hand-written, and a rollback never touches it."""
    out = [CATALOG / "catalog.json", CATALOG / "README.md", ARCHIVES]
    for cid in ogim.COLLECTION_IDS:
        d = CATALOG / cid
        out += [d / "collection.json", d / "README.md", d / "AGENTS.md", d / "thumbnail.png"]
        out += sorted((d / "styles").glob("*.json")) if (d / "styles").exists() else []
    return [p for p in out if p.exists()]


def version_label(stamp: str) -> str:
    """2026-12-24T21:57:00Z -> 2026-12-24T215700Z (two syncs a day never share a key)."""
    return stamp.replace(":", "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--probe-only", action="store_true")
    ap.add_argument("--work", type=Path, default=ROOT.parent / "ogim-work")
    ap.add_argument("--force", action="store_true", help="rebuild even if no version changed")
    ap.add_argument("--dry-run", action="store_true", help="report and stop before building")
    ap.add_argument("--memory", default="24GB", help="DuckDB memory limit for the rebuild")
    ap.add_argument("--threads", type=int, default=16)
    ap.add_argument("--drop-source", action="store_true",
                    help="delete the downloaded GeoPackage after the build (CI disk)")
    args = ap.parse_args()
    if args.probe_only or args.dry_run:
        return sync_once(args)  # writes nothing
    with build_data.locked(args.work.resolve()):
        return sync_once(args)


def sync_once(args) -> int:
    old = json.loads(UPSTREAM.read_text())
    new = probe()
    diff = compare(old, new)
    print(json.dumps({"recorded": [old["record_id"], old["version"]],
                      "latest": [new["record_id"], new["version"]], **diff}, indent=1))
    if diff["license"] or diff["layout"] or diff["concept"]:
        if diff["license"]:
            print(f"The licence changed from {old['license']!r} to {new['license']!r}. "
                  "A person must review it.", file=sys.stderr)
        if diff["layout"]:
            print(f"The newest version has {new['gpkg_count']} GeoPackages, not one. A new "
                  "layout needs a reviewed catalog version.", file=sys.stderr)
        if diff["concept"]:
            print(f"The record belongs to concept {new['concept_id']}, not "
                  f"{ogim.CONCEPT_ID}.", file=sys.stderr)
        output(changed="false")
        return 2
    data = bool(diff["record"] or diff["file"] or args.force)
    if args.probe_only:
        output(changed="probe" if data else "false")
        return 0
    if not data:
        print("Zenodo has no newer OGIM version; nothing to do")
        output(changed="false")
        return 0
    if args.dry_run:
        print(f"dry run: would rebuild from {new['version']} (record {new['record_id']})"
              + (" (--force)" if not (diff["record"] or diff["file"]) else ""))
        output(changed="false")
        return 0
    stamp = now()
    candidate = {**{k: v for k, v in new.items() if k != "gpkg_count"},
                 "checked": stamp, "synced": stamp,
                 "data_synced": old.get("data_synced")}
    saved = {p: p.read_text() for p in (REPORT, UPSTREAM)}
    snapshot = {p: p.read_bytes() for p in generated_files()}
    try:
        return rebuild(args, old, candidate, stamp)
    except BaseException:
        for path, text in saved.items():
            path.write_text(text)
        for path in generated_files():
            if path not in snapshot:
                path.unlink()
        for path, blob in snapshot.items():
            if not path.exists() or path.read_bytes() != blob:
                path.write_bytes(blob)
        print("sync failed: the generated catalog files, tools/build_report.json and "
              "tools/upstream.json restored", file=sys.stderr)
        raise


def rebuild(args, old: dict, candidate: dict, stamp: str) -> int:
    work = args.work.resolve()
    old_report = json.loads(REPORT.read_text())
    # Into a work dir of its own, so a rebuild that changes nothing leaves the
    # files in <work>/publish (which match the catalog's checksums) alone.
    build = work / "sync"
    with build_data.locked(build):
        report = build_data.run(build, candidate, fresh=False, memory=args.memory,
                                threads=args.threads, drop_source=args.drop_source)
    changed = [c for c in ogim.COLLECTION_IDS
               if report["collections"][c]["row_hash"]
               != old_report["collections"].get(c, {}).get("row_hash")]
    data_stage = work / "stage-data"
    if data_stage.exists():
        shutil.rmtree(data_stage)
    if not changed:
        # Same rows (a forced rebuild, or a version that changed nothing the
        # mirror carries): the bucket keeps the files built before. Record the
        # new version as checked; the source asset still names the version
        # the files were built from.
        REPORT.write_text(json.dumps(old_report, indent=1, sort_keys=True) + "\n")
        kept = {**old, "checked": stamp, "synced": stamp, "latest_seen": {
            **{k: candidate[k] for k in ("record_id", "version", "doi", "published")},
            "md5": candidate["file"]["md5"]}}
        UPSTREAM.write_text(json.dumps(kept, indent=1) + "\n")
        print("rebuilt, same content; recording the check, metadata only")
        subprocess.run([sys.executable, str(ROOT / "tools" / "make_catalog.py")], check=True)
        output(changed="metadata", collections="")
        return 0
    # Every collection names the version it was built from in its source
    # asset and description, so a new version republishes every collection;
    # only the changed ones get an archive entry and new data files.
    label = version_label(old.get("data_synced") or old["synced"])
    archives = json.loads(ARCHIVES.read_text()) if ARCHIVES.exists() else {}
    pending = []
    for cid in changed:
        coll = json.loads((CATALOG / cid / "collection.json").read_text())
        for key in ("data", "pmtiles"):
            if key not in coll["assets"]:
                continue  # the source table has no PMTiles
            a = coll["assets"][key]
            rel = a["href"].removeprefix("./")
            pending.append({"collection": cid, "key": key, "label": label,
                            "version": old["version"], "record_id": old["record_id"],
                            "from": f"{cid}/{rel}",
                            "to": f"{cid}/versions/{label}/{rel}",
                            "file:size": a["file:size"], "file:checksum": a["file:checksum"]})
    archives.setdefault("entries", [])
    known = {e["to"] for e in archives["entries"]}
    archives["entries"] += [e for e in pending if e["to"] not in known]
    ARCHIVES.write_text(json.dumps(archives, indent=1, sort_keys=True) + "\n")
    candidate["data_synced"] = stamp
    UPSTREAM.write_text(json.dumps(candidate, indent=1) + "\n")
    catalog = [sys.executable, str(ROOT / "tools" / "make_catalog.py"),
               "--data-dir", str(build / "publish")]
    subprocess.run(catalog, check=True)
    thumb = subprocess.run([sys.executable, str(ROOT / "tools" / "thumbnail.py"),
                            "--data-dir", str(build / "publish")])
    if thumb.returncode != 0:
        print("thumbnail render failed or no server; the previous thumbnails stay")
    subprocess.run(catalog, check=True)
    # Every collection's files are staged, not only the changed ones: the
    # new collection.json records the new build's checksums, and a PMTiles
    # rebuild is not byte-for-byte repeatable.
    for cid in ogim.COLLECTION_IDS:
        for f in sorted((build / "publish" / cid).glob("*")):
            if f.is_file():
                dest = data_stage / cid / f.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                os.link(f, dest)
    print(f"staged {', '.join(changed)}: new files in {data_stage}")
    print("then, in this order:\n"
          "  python3 tools/archive.py --confirm\n"
          f"  python3 tools/upload_data.py --confirm --force --data-dir {data_stage}\n"
          "  commit catalog/ and tools/*.json, and merge: publish.yml uploads the metadata")
    output(changed="true", collections=",".join(changed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
