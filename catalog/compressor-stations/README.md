# OGIM: natural gas compressor stations

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/compressor-stations/collection.json) · [Source repository](https://github.com/portolan-mirrors/ogim) · [Report a problem](https://github.com/portolan-mirrors/ogim/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ogim)

EDF's description of the layer: "natural gas compressor stations regulate the flow and pressure of natural gas for pipeline transportation of natural gas (e.g., within and across states). Often, but not always, these stations are located at points along a transportation pipeline." The layer `Natural_Gas_Compressor_Stations` of the [OGIM database](https://zenodo.org/records/24505991) v3.1, by EDF and MethaneSAT, as GeoParquet with PMTiles. Every attribute is kept as published, including OGIM's missing-value codes (`N/A`, -999, 1900-01-01). CC BY 4.0. Read the [agent guide](AGENTS.md) before you query.

## What the data shows

This version has **12,156 records** (`table:row_count`) in 7 values of `COUNTRY`: CANADA (7,479), UNITED STATES OF AMERICA (4,273), ARGENTINA (227), MEXICO (87), BOLIVIA (41), BRAZIL (32), VENEZUELA (17). Source dates (`SRC_DATE`) run from 2013-03-01 to 2025-02-03. Every `LATITUDE`/`LONGITUDE` pair lies on the geometry (measured: distance 0).

## Sources and dates

Where the records come from, measured at build time: `SRC_REF_ID` joined to the [data-catalog](../data-catalog/README.md) collection, and the range of `SRC_DATE` (the publication date of the original source) in each group. A comma-separated `SRC_REF_ID` means the attributes came from several sources.

| `SRC_REF_ID` | Source (`SRC_NAME`, publication year) | `SRC_DATE` | Records |
|---|---|---|---|
| 3,4 | PETRINEX (AB FACILITY INFRASTRUCTURE DATASET) (2025); ALBERTA ENERGY REGULATOR (2025) | 2025-02-03 | 6,257 |
| 90 | MARCHESE ET AL, 2015 (2015) | 2015-08-01 | 2,433 |
| 87 | HOMELAND INFRASTRUCTURE FOUNDATION-LEVEL DATA (2022) | 2022-12-10 | 1,840 |
| 40,41,42,43 | GOVERNMENT OF SASKATCHEWAN (2022); GOVERNMENT OF SASKATCHEWAN (2025); GOVERNMENT OF SASKATCHEWAN (2025); GOVERNMENT OF SASKATCHEWAN (2025) | 2025-02-02 | 448 |
| 26 | BRITISH COLUMBIA ENERGY REGULATOR (2025) | 2025-01-28 | 447 |
| 9 | ALBERTA ENERGY REGULATOR (2025) | 2025-02-02 | 327 |
| 110 | ARGENTINA SECRETARÍA DE ENERGÍA (2025) | 2025-01-01 | 155 |
| 225 | COMISIÓN NACIONAL DE HIDROCARBUROS (2022) | 2022-07-18 | 87 |
| 237 | ARGENTINA SECRETARÍA DE ENERGÍA (2023) | 2023-06-29 | 61 |
| 123 | GEOBOLIVIA (2013) | 2013-03-01 | 41 |
| 267 | EMPRESA DE PESQUISA ENERGÉTICA (2024) | 2024-07-01 | 32 |
| 132 | ARCGIS ONLINE (2017) | 2017-01-01 | 17 |

1 more source combination holds the other 11 records; the [catalog guide](../AGENTS.md#joining-records-to-their-sources) counts records per source.

## Quickstart

DuckDB, straight from the bucket. More recipes, and the quirks a query will hit, are in the
[agent guide](AGENTS.md).

```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 5;
```

## Files

| Asset | File |
|---|---|
| GeoParquet | [`compressor-stations.parquet`](https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet) |
| PMTiles | [`compressor-stations.pmtiles`](https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.pmtiles) |
| Source GeoPackage (every layer) | [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content) |
| EDF's v2.7 README and schema | [PDF](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf) |

## Styles

| Style | What it shows |
|---|---|
| Natural gas compressor stations by status | OGIM's standardized status (`OGIM_STATUS`, the authors' bins of the source's own `FAC_STATUS`), one colour per status: greens operating or producing, yellows planned, reds inactive or abandoned, grey `N/A`. |
| Natural gas compressor stations by horsepower (default) | Station horsepower (`SITE_HP`) in three classes: under 2,000, 2,000 to 10,000, and 10,000 hp or more. Grey where it is missing (-999), which is most stations. |
| Natural gas compressor stations by data quality score | OGIM's aggregate data quality score (`AGGREGATE_QUALITY_SCORE`, 0 to 1) in four classes: under 0.5, 0.5 to 0.75, 0.75 to 0.9, and 0.9 or more; red is lowest. |

The data browser draws a legend only for polygon layers; the point and line styles are described here.

## Schema

Shared with the other layers, described in the root README's [core columns](../README.md#core-columns): `OGIM_ID`, `CATEGORY`, `REGION`, `COUNTRY`, `STATE_PROV`, `SRC_REF_ID`, `SRC_DATE`, `ON_OFFSHORE`, `FAC_NAME`, `FAC_ID`, `FAC_TYPE`, `FAC_STATUS`, `OGIM_STATUS`, `OPERATOR`, `INSTALL_DATE`, `COMMODITY`, `LATITUDE`, `LONGITUDE`, `ATTRIBUTE_SCORE`, `DATA_SOURCE_SCORE`, `UPDATE_FREQUENCY_SCORE`, `AGGREGATE_QUALITY_SCORE`. This layer's own columns:

| Column | Type | Description |
|---|---|---|
| `LIQ_CAPACITY_BPD` | float64 | README: "Facility capacity for O&G liquids, in barrels per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `LIQ_THROUGHPUT_BPD` | float64 | README: "Facility throughput for O&G liquids, in barrels per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `GAS_CAPACITY_MMCFD` | float64 | README: "Facility capacity for natural gas, in million cubic ft. per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `GAS_THROUGHPUT_MMCFD` | float64 | README: "Facility througput [sic] for natural gas, in million cubic ft. per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `NUM_COMPR_UNITS` | int64 | README: "Number of compressor units present at facility." Missing values are -999 (README: "-999 to numerical attributes"). |
| `NUM_STORAGE_TANKS` | int64 | README: "Number of storage tanks at the facility." Missing values are -999 (README: "-999 to numerical attributes"). |
| `SITE_HP` | float64 | README: "Horsepower of the facility." Missing values are -999 (README: "-999 to numerical attributes"). |
| `geometry` | binary | The Point geometry, WKB, in OGC:CRS84 (longitude, latitude: the GeoPackage's EPSG:4326 in the order it stores), unchanged. |
| `bbox` | struct | Added by this mirror. The feature's bounding box (GeoParquet 1.1 covering), for fast spatial filters. |

## Provenance

- Source: [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content), layer `Natural_Gas_Compressor_Stations`, from [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991) (DOI [10.5281/zenodo.24505991](https://doi.org/10.5281/zenodo.24505991), published 2026-11-24). Zenodo MD5 `478d2f29a562cff35c3a477ff36d679b`, sha256 `c782abe323389ad98e7eb168deea1e618a32f7d944ba0d977af90df0240538d6`. The layer's GeoPackage `last_change` is 2026-09-17T17:55:13.639Z.
- Conversion: [`tools/build_data.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/build_data.py), with DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped (`OGIM_ID` is the key); geometry unchanged; rows in Hilbert order; PMTiles by tippecanoe.
- Metadata last regenerated: 2026-12-25T09:15:17Z. A weekly job asks Zenodo for a newer OGIM version ([`tools/sync.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/sync.py)).

## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
