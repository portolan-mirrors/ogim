#!/usr/bin/env python3
"""Offline checks of the sync's change detection (tools/sync.py).

No network: a Zenodo record is faked from the shape the API returns.

1. describe() picks the one GeoPackage, strips the md5: prefix and builds the
   download URL for that record.
2. compare() sees nothing for the recorded version, a new version for a new
   record id or a new MD5, and flags a licence change, a second GeoPackage
   and a foreign concept record (each stops the run with exit 2).
3. tools/upstream.json is in the shape the probe writes, names the concept
   record of tools/ogim.py, and pins a .gpkg with an MD5.
4. Every archive entry in tools/archives.json has a create-only target under
   its collection's versions/ folder.

    python3 tests/test_sync.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import ogim  # noqa: E402
import sync  # noqa: E402

failures: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)
    print(f"FAIL  {msg}")


def record(rid: int, md5: str, lic: str = ogim.LICENSE_ZENODO, extra=(), concept=ogim.CONCEPT_ID):
    files = [{"key": f"OGIM_v{rid}.gpkg", "size": 10, "checksum": f"md5:{md5}"}]
    files += [{"key": k, "size": 1, "checksum": "md5:00"} for k in extra]
    return {"id": rid, "conceptrecid": concept, "doi": f"10.5281/zenodo.{rid}",
            "metadata": {"version": f"v{rid}", "title": "OGIM", "publication_date": "2026-11-24",
                         "license": {"id": lic}},
            "files": files}


old = sync.describe(record(1, "aa"))
if old["file"]["md5"] != "aa" or old["gpkg_count"] != 1:
    fail(f"describe picked {old['file']}")
if old["file"]["url"] != f"{ogim.ZENODO_API}/1/files/OGIM_v1.gpkg/content":
    fail(f"describe built {old['file']['url']}")

same = sync.compare(old, sync.describe(record(1, "aa")))
if any(same.values()):
    fail(f"the recorded version compares as changed: {same}")
newer = sync.compare(old, sync.describe(record(2, "bb")))
if not (newer["record"] and newer["file"]):
    fail(f"a new version is not seen: {newer}")
lic = sync.compare(old, sync.describe(record(1, "aa", lic="cc-by-nc-4.0")))
if not lic["license"]:
    fail("a licence change is not seen")
two = sync.compare(old, sync.describe(record(2, "bb", extra=["OGIM_extra.gpkg"])))
if not two["layout"]:
    fail("a second GeoPackage is not seen")
pdf = sync.compare(old, sync.describe(record(1, "aa", extra=["README.pdf"])))
if not pdf["files"] or pdf["layout"]:
    fail(f"an added PDF should change the file list only: {pdf}")
foreign = sync.compare(old, sync.describe(record(3, "cc", concept="999")))
if not foreign["concept"]:
    fail("a record of another concept is not seen")

up = json.loads((ROOT / "tools" / "upstream.json").read_text())
for key in ("concept_id", "record_id", "doi", "version", "published", "license", "files",
            "file", "checked", "synced", "data_synced"):
    if key not in up:
        fail(f"tools/upstream.json has no {key}")
if up.get("concept_id") != ogim.CONCEPT_ID:
    fail(f"tools/upstream.json concept {up.get('concept_id')} is not {ogim.CONCEPT_ID}")
if up.get("license") != ogim.LICENSE_ZENODO:
    fail(f"tools/upstream.json licence {up.get('license')}")
f = up.get("file") or {}
if not str(f.get("key", "")).endswith(".gpkg") or len(str(f.get("md5", ""))) != 32:
    fail(f"tools/upstream.json pins {f}")

arch = ROOT / "tools" / "archives.json"
for e in (json.loads(arch.read_text()).get("entries", []) if arch.exists() else []):
    if not e["to"].startswith(f"{e['collection']}/versions/{e['label']}/"):
        fail(f"archive entry {e['to']} is not under {e['collection']}/versions/")

if failures:
    raise SystemExit(1)
print("sync change-detection checks passed")
