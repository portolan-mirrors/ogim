# OGIM: equipment and components

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/equipment-components/collection.json) · [Source repository](https://github.com/portolan-mirrors/ogim) · [Report a problem](https://github.com/portolan-mirrors/ogim/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ogim)

EDF's description of the layer: "locations of O&G equipment and components at larger facilities (e.g., valves and dehydrators)." The layer `Equipment_and_Components` of the [OGIM database](https://zenodo.org/records/24505991) v3.1, by EDF and MethaneSAT, as GeoParquet with PMTiles. Every attribute is kept as published, including OGIM's missing-value codes (`N/A`, -999, 1900-01-01). CC BY 4.0. Read the [agent guide](AGENTS.md) before you query.

## What the data shows

This version has **98,047 records** (`table:row_count`) in 3 values of `COUNTRY`: ARGENTINA (77,644), CANADA (20,170), MEXICO (233). Source dates (`SRC_DATE`) run from 2014-06-20 to 2025-02-02. Every `LATITUDE`/`LONGITUDE` pair lies on the geometry (measured: distance 0).

## Sources and dates

Where the records come from, measured at build time: `SRC_REF_ID` joined to the [data-catalog](../data-catalog/README.md) collection, and the range of `SRC_DATE` (the publication date of the original source) in each group. A comma-separated `SRC_REF_ID` means the attributes came from several sources.

| `SRC_REF_ID` | Source (`SRC_NAME`, publication year) | `SRC_DATE` | Records |
|---|---|---|---|
| 110 | ARGENTINA SECRETARÍA DE ENERGÍA (2025) | 2025-01-01 | 77,454 |
| 29 | BRITISH COLUMBIA ENERGY REGULATOR (2025) | 2025-01-29 | 16,350 |
| 59 | GOVERNMENT OF ONTARIO (2014) | 2014-06-20 | 2,348 |
| 26 | BRITISH COLUMBIA ENERGY REGULATOR (2025) | 2025-01-28 | 524 |
| 61 | NATURAL RESOURCES CANADA (2019) | 2019-07-24 | 269 |
| 225 | COMISIÓN NACIONAL DE HIDROCARBUROS (2022) | 2022-07-18 | 233 |
| 10 | NATURAL RESOURCES CANADA (2019) | 2019-07-24 | 224 |
| 44 | NATURAL RESOURCES CANADA (2019) | 2019-07-24 | 206 |
| 109 | ARGENTINA SECRETARÍA DE ENERGÍA (2023) | 2023-05-02 | 190 |
| 9 | ALBERTA ENERGY REGULATOR (2025) | 2025-02-02 | 123 |
| 63 | NATURAL RESOURCES CANADA (2019) | 2019-07-24 | 67 |
| 53 | NATURAL RESOURCES CANADA (2019) | 2019-07-24 | 53 |

2 more source combinations hold the other 6 records; the [catalog guide](../AGENTS.md#joining-records-to-their-sources) counts records per source.

## Quickstart

DuckDB, straight from the bucket. More recipes, and the quirks a query will hit, are in the
[agent guide](AGENTS.md).

```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/equipment-components/equipment-components.parquet')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 5;
```

## Files

| Asset | File |
|---|---|
| GeoParquet | [`equipment-components.parquet`](https://data.source.coop/portolan-mirrors/ogim/equipment-components/equipment-components.parquet) |
| PMTiles | [`equipment-components.pmtiles`](https://data.source.coop/portolan-mirrors/ogim/equipment-components/equipment-components.pmtiles) |
| Source GeoPackage (every layer) | [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content) |
| EDF's v2.7 README and schema | [PDF](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf) |

## Styles

| Style | What it shows |
|---|---|
| Equipment and components by data quality score (default) | OGIM's aggregate data quality score (`AGGREGATE_QUALITY_SCORE`, 0 to 1) in four classes: under 0.5, 0.5 to 0.75, 0.75 to 0.9, and 0.9 or more; red is lowest. |
| Equipment and components by status | OGIM's standardized status (`OGIM_STATUS`, the authors' bins of the source's own `FAC_STATUS`), one colour per status: greens operating or producing, yellows planned, reds inactive or abandoned, grey `N/A`. |

The data browser draws a legend only for polygon layers; the point and line styles are described here.

## Schema

Shared with the other layers, described in the root README's [core columns](../README.md#core-columns): `OGIM_ID`, `CATEGORY`, `REGION`, `COUNTRY`, `STATE_PROV`, `SRC_REF_ID`, `SRC_DATE`, `ON_OFFSHORE`, `FAC_NAME`, `FAC_ID`, `FAC_TYPE`, `FAC_STATUS`, `OGIM_STATUS`, `OPERATOR`, `INSTALL_DATE`, `COMMODITY`, `LATITUDE`, `LONGITUDE`, `ATTRIBUTE_SCORE`, `DATA_SOURCE_SCORE`, `UPDATE_FREQUENCY_SCORE`, `AGGREGATE_QUALITY_SCORE`. This layer's own columns:

| Column | Type | Description |
|---|---|---|
| `geometry` | binary | The Point geometry, WKB, in OGC:CRS84 (longitude, latitude: the GeoPackage's EPSG:4326 in the order it stores), unchanged. |
| `bbox` | struct | Added by this mirror. The feature's bounding box (GeoParquet 1.1 covering), for fast spatial filters. |

## Provenance

- Source: [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content), layer `Equipment_and_Components`, from [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991) (DOI [10.5281/zenodo.24505991](https://doi.org/10.5281/zenodo.24505991), published 2026-11-24). Zenodo MD5 `478d2f29a562cff35c3a477ff36d679b`, sha256 `c782abe323389ad98e7eb168deea1e618a32f7d944ba0d977af90df0240538d6`. The layer's GeoPackage `last_change` is 2026-09-17T17:51:30.237Z.
- Conversion: [`tools/build_data.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/build_data.py), with DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped (`OGIM_ID` is the key); geometry unchanged; rows in Hilbert order; PMTiles by tippecanoe.
- Metadata last regenerated: 2026-12-25T09:15:17Z. A weekly job asks Zenodo for a newer OGIM version ([`tools/sync.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/sync.py)).

## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
