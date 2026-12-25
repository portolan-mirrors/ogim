# OGIM: data sources (Data_Catalog)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/data-catalog/collection.json) · [Source repository](https://github.com/portolan-mirrors/ogim) · [Report a problem](https://github.com/portolan-mirrors/ogim/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ogim)

The source table of the [OGIM database](https://zenodo.org/records/24505991) v3.1: one row per publication or web portal EDF drew records from, with its URL, publisher, publication date, update frequency and the layers it feeds. Every record in the other collections names its source(s) in `SRC_REF_ID`; join it to `SRC_ID` here (the [catalog guide](../AGENTS.md#joining-records-to-their-sources) has the query). Plain Parquet: the GeoPackage table has no geometry. CC BY 4.0.

## What the data shows

This version lists **208 sources** (`table:row_count`). By type (`SRC_TYPE`): `GOVERNMENT` (177), `COMPANY` (12), `ACADEMIA` (10), `ARCGIS ONLINE` (4), `NGO` (4), `OGINFRA.COM` (1).


## Quickstart

DuckDB, straight from the bucket. More recipes, and the quirks a query will hit, are in the
[agent guide](AGENTS.md).

```sql
SELECT SRC_ID, SRC_NAME, SRC_YEAR, UPDATE_FREQ, SRC_URL
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet')
ORDER BY SRC_ID
LIMIT 5;
```

## Files

| Asset | File |
|---|---|
| Parquet | [`data-catalog.parquet`](https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet) |
| Source GeoPackage (every layer) | [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content) |
| EDF's v2.7 README and schema | [PDF](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf) |

## Schema

| Column | Type | Description |
|---|---|---|
| `SRC_ID` | int64 | README: "Identification number unique to the particular data source." |
| `SRC_URL` | string | README: "URL to the webpage that describes the data and offers it for download." Null for the OGIM team's own edits (SRC_ID 300). Some links are dead (see NOTES). |
| `SRC_NAME` | string | README: "Source agency or name (written out fully)." |
| `SRC_ALIAS` | string | README: "Optional short-name for source; may be an abbreviation of the source agency, or the name/username of the original data author." The text `None` occurs where there is no alias. |
| `SRC_TYPE` | string | README: "General categorization of the source type, as determined by OGIM team." |
| `SRC_YEAR` | int64 | README: "Year that source was published." |
| `SRC_MNTH` | int64 | README: "Month that source was published." |
| `PUB_PRIV` | string | README: "Public availability of data." `PUBLIC` in every row of this release. |
| `PROD_DATA` | int64 | README: "Does the original data source report O&G production values?" 0 or 1. |
| `UPDATE_FREQ` | string | README: "Frequency with which the source is usually updated." |
| `LASTVISIT` | string | README: "Date on which an EDF analyst last visited the source URL; YYYY-MM-DD format." Text. |
| `REGION` | string | README (Data Catalog): "Region in which data lies." Its own vocabulary (`NORTH AMERICA`, `GLOBAL`, ...), not the infrastructure layers' IEA regions. |
| `COUNTRY` | string | README (Data Catalog): "If applicable, country in which data lies." Its own spelling (`UNITED STATES`, not `UNITED STATES OF AMERICA`). |
| `STATE_PROV` | string | README (Data Catalog): "If applicable, state or province in which data lies." `NATIONAL`, `SUB-NATIONAL` and `VARIOUS` also occur. |
| `NOTES` | string | README: "Internal notes about the source or its contents." The text `None` occurs where there is no note. |
| `HAS_WELLS` | int64 | README: "Does this data source contain any records that are included in the Oil and Natural Gas Wells layer?" 0 or 1. |
| `HAS_PLATFORMS` | int64 | README: "Does this data source contain any records that are included in the Offshore Platforms layer?" 0 or 1. |
| `HAS_COMPRESSORS` | int64 | README: "Does this data source contain any records that are included in the Natural Gas Compressor Stations layer?" 0 or 1. |
| `HAS_PROCESSING` | int64 | README: "Does this data source contain any records that are included in the Gathering and Processing layer?" 0 or 1. |
| `HAS_REFINERIES` | int64 | README: "Does this data source contain any records that are included in the Crude Oil Refineries layer?" 0 or 1. |
| `HAS_TERMINALS` | int64 | README: "Does this data source contain any records that are included in the Petroleum Terminals layer?" 0 or 1. |
| `HAS_LNG` | int64 | README: "Does this data source contain any records that are included in the LNG Facilities layer?" 0 or 1. |
| `HAS_INJ_DISP` | int64 | README: "Does this data source contain any records that are included in the Injection and Disposal layer?" 0 or 1. |
| `HAS_TANKS` | int64 | README: "Does this data source contain any records that are included in the Tank Battery layer?" 0 or 1. |
| `HAS_EQUIP_COMP` | int64 | README: "Does this data source contain any records that are included in the Equipment and Components layer?" 0 or 1. |
| `HAS_OTHER` | int64 | README: "Does this data source contain any records that are included in the Stations - Other layer?" 0 or 1. |
| `HAS_PIPELINES` | int64 | README: "Does this data source contain any records that are included in the Oil and Natural Gas Pipelines layer?" 0 or 1. |
| `HAS_BASINS` | int64 | README: "Does this data source contain any records that are included in the Oil and Natural Gas Basins layer?" 0 or 1. |
| `HAS_FIELDS` | int64 | README: "Does this data source contain any records that are included in the Oil and Natural Gas Fields layer?" 0 or 1. |
| `HAS_BLOCKS` | int64 | README: "Does this data source contain any records that are included in the Oil and Natural Gas License Blocks layer?" 0 or 1. |
| `HAS_PRODUCTION` | int64 | README: "Does this data source contain any records that are included in the Oil and Natural Gas Production layer?" 0 or 1. |
| `HAS_FLARES` | int64 | README: "Does this data source contain any records that are included in the Natural Gas Flaring Detections layer?" 0 or 1. |

## Provenance

- Source: [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content), layer `Data_Catalog`, from [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991) (DOI [10.5281/zenodo.24505991](https://doi.org/10.5281/zenodo.24505991), published 2026-11-24). Zenodo MD5 `478d2f29a562cff35c3a477ff36d679b`, sha256 `c782abe323389ad98e7eb168deea1e618a32f7d944ba0d977af90df0240538d6`. The layer's GeoPackage `last_change` is 2026-09-17T18:07:32.174Z.
- Conversion: [`tools/build_data.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/build_data.py), with DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped (`SRC_ID` is the key).
- Metadata last regenerated: 2026-12-25T09:15:17Z. A weekly job asks Zenodo for a newer OGIM version ([`tools/sync.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/sync.py)).

## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
