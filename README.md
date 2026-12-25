# OGIM (Oil and Gas Infrastructure Mapping database): Portolan mirror

A [Portolan](https://www.portolan-sdi.org/) catalog of the
[Oil and Gas Infrastructure Mapping (OGIM) database](https://doi.org/10.5281/zenodo.7466757) by
the Environmental Defense Fund (EDF) and MethaneSAT. It covers wells, pipelines, compressor
stations, processing plants, refineries, LNG terminals and other oil and gas infrastructure,
compiled from public sources. Each layer of EDF's GeoPackage becomes a collection, as
GeoParquet with PMTiles, STAC metadata, styles, thumbnails and agent guides.

- Catalog: <https://data.source.coop/portolan-mirrors/ogim/catalog.json>
- Hosting page: <https://source.coop/portolan-mirrors/ogim>
- Data browser: <https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/catalog.json>
- Request: [portolan-data#43](https://github.com/portolan-sdi/portolan-data/issues/43)
- Contact: nissim@radiant.earth

The catalog's [README](catalog/README.md) lists the 19 collections with their record counts,
source dates and known gaps.

## What the conversion does

- Source: the single GeoPackage of the newest OGIM version on Zenodo, pinned in
  [`tools/upstream.json`](tools/upstream.json). The download must match the MD5 Zenodo lists.
  Downloads are serial, send a generic User-Agent, and back off on 429 and 403.
- GeoParquet (one per layer): every attribute copied unchanged, including OGIM's missing-value
  codes (`N/A`, -999, `1900-01-01`). The geometry is unchanged in OGC:CRS84. Each file adds a
  `bbox` covering column and stores rows in Hilbert order. The GeoPackage row id `fid` is
  dropped: `OGIM_ID` is the key, and the build checks that it is unique.
- The `Data_Catalog` table (EDF's list of sources) has no geometry, so it becomes plain Parquet.
- PMTiles: a column subset per layer. Small layers keep every feature at every zoom. Dense
  layers (wells, production, tank batteries, pipelines) drop the densest features at low zooms
  only, and keep every feature at the maximum zoom.
- Styles: status, data quality score and source age for most layers, plus the measure that
  matters for each layer (pipe diameter, horsepower, capacity, throughput, gas flared, gas and
  oil produced, area). The build counts the rows in every class of every style. It stops if a
  class is empty or a category value has no colour.
- DuckDB spatial's `ST_Read` returns some features twice when a layer's fids have gaps. The build
  proves that the copies are identical, keeps one of each, and checks the count against SQLite.

## License

OGIM is licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): that is the Zenodo
licence field of every version, and Google Earth Engine's catalog entry for OGIM says the same.
The converted files, styles, the data layer of the thumbnails and this catalog's metadata and
documentation are shared under CC BY 4.0 too. The thumbnails draw the data over the Esri World
Light Gray Base basemap (Esri, HERE, Garmin, (c) OpenStreetMap contributors, and the GIS user
community). That basemap is Esri's, under Esri's terms, and CC BY 4.0 does not cover it.

Cite the papers the Zenodo record names (see the catalog README for the exact text):
O'Brien et al. (2026, in review) for v3, and Omara et al. (2023), *Earth System Science Data*
15, 3761–3790, <https://doi.org/10.5194/essd-15-3761-2023>.

The code in `tools/` and `tests/` is under the Apache License 2.0 in [LICENSE](LICENSE).

## How this mirror stays current

EDF publishes each OGIM release as a new version of one Zenodo record, and a published version's
files never change. The [Sync workflow](.github/workflows/sync.yml) runs every Monday with no
person or agent involved:

1. **Probe** (one Zenodo API request): the newest version of the concept record, with its files
   (name, size, MD5) and licence, compared with [`tools/upstream.json`](tools/upstream.json).
   Almost every week the run stops here.
2. **A new version**: download its GeoPackage on the runner, check the MD5, and rebuild every
   layer. The guards stop the run on a new or missing layer, a column with no researched
   description, a new geometry type, or a category value with no colour. Adding a layer is a
   reviewed decision, never automatic.
3. If every layer's rows hash the same as before, nothing is republished; only the record of the
   check changes. Otherwise, before any upload, each outgoing GeoParquet and PMTiles is
   downloaded, checked against its `file:checksum`, and copied create-only to
   `<collection>/versions/<sync time>/` ([`tools/archive.py`](tools/archive.py)). Then the new data
   and the metadata are uploaded with the portolan-mirrors org OIDC role. A separate job commits
   the new metadata.
4. **A changed licence, or anything other than exactly one GeoPackage in the record**: the run
   fails and opens an issue for a person to review.

The schedule re-enables itself through the API, so GitHub's 60-day inactivity rule does not
switch it off. Each week a [Docs check](.github/workflows/docs-check.yml) runs every documented
query and claim check against the bucket. It also runs rashid on the published catalog, checks
that the bucket matches `main`, and opens an issue when any of these fail.

## Working on it

See [AGENTS.md](AGENTS.md) for the generators, the rebuild commands and the publish path, and
[docs/conformance.md](docs/conformance.md) for the validator gate.
