# OGIM: oil and natural gas pipelines

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/pipelines/collection.json) · [Source repository](https://github.com/portolan-mirrors/ogim) · [Report a problem](https://github.com/portolan-mirrors/ogim/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ogim)

EDF's description of the layer: "pipelines that transport crude oil or natural gas." The layer `Oil_and_Natural_Gas_Pipelines` of the [OGIM database](https://zenodo.org/records/24505991) v3.1, by EDF and MethaneSAT, as GeoParquet with PMTiles. Every attribute is kept as published, including OGIM's missing-value codes (`N/A`, -999, 1900-01-01). CC BY 4.0. Read the [agent guide](AGENTS.md) before you query.

## What the data shows

This version has **1,858,109 records** (`table:row_count`) in 224 values of `COUNTRY`; the most are in CANADA (1,197,382), UNITED STATES OF AMERICA (517,327), ARGENTINA (123,284), MEXICO (11,516), SAUDI ARABIA (2,487), UNITED KINGDOM (1,594), UNITED ARAB EMIRATES (860), BRAZIL (361). Source dates (`SRC_DATE`) run from 2014-01-01 to 2025-02-03.

## Sources and dates

Where the records come from, measured at build time: `SRC_REF_ID` joined to the [data-catalog](../data-catalog/README.md) collection, and the range of `SRC_DATE` (the publication date of the original source) in each group. A comma-separated `SRC_REF_ID` means the attributes came from several sources.

| `SRC_REF_ID` | Source (`SRC_NAME`, publication year) | `SRC_DATE` | Records |
|---|---|---|---|
| 11 | GOVERNMENT OF ALBERTA (2023) | 2023-12-15 | 769,919 |
| 197 | TEXAS RAILROAD COMMISSION (2025) | 2025-01-29 | 483,916 |
| 222 | ALBERTA ENERGY REGULATOR (2025) | 2025-02-02 | 322,323 |
| 115 | ARGENTINA SECRETARÍA DE ENERGÍA (2025) | 2025-02-01 | 123,000 |
| 46 | SASKATCHEWAN MINING AND PETROLEUM ATLAS (2025) | 2025-02-03 | 97,105 |
| 96 | HOMELAND INFRASTRUCTURE FOUNDATION-LEVEL DATA (2020) | 2020-10-21 | 33,225 |
| 228 | COMISIÓN NACIONAL DE HIDROCARBUROS (2025) | 2025-02-02 | 11,343 |
| 22 | OIL AND GAS INFRASTRUCTURE WEBSITE (2014) | 2014-01-01 | 6,950 |
| 33 | BRITISH COLUMBIA ENERGY REGULATOR (2025) | 2025-01-31 | 5,143 |
| 61 | NATURAL RESOURCES CANADA (2019) | 2019-07-24 | 1,151 |
| 31 | NATURAL RESOURCES CANADA (2019) | 2019-07-24 | 655 |
| 158 | U.S. GEOLOGICAL SURVEY (2021) | 2021-08-13 | 576 |

21 more source combinations hold the other 2,803 records; the [catalog guide](../AGENTS.md#joining-records-to-their-sources) counts records per source.

## Quickstart

DuckDB, straight from the bucket. More recipes, and the quirks a query will hit, are in the
[agent guide](AGENTS.md).

```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/pipelines/pipelines.parquet')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 5;
```

## Files

| Asset | File |
|---|---|
| GeoParquet | [`pipelines.parquet`](https://data.source.coop/portolan-mirrors/ogim/pipelines/pipelines.parquet) |
| PMTiles | [`pipelines.pmtiles`](https://data.source.coop/portolan-mirrors/ogim/pipelines/pipelines.pmtiles) |
| Source GeoPackage (every layer) | [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content) |
| EDF's v2.7 README and schema | [PDF](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf) |

## Styles

| Style | What it shows |
|---|---|
| Oil and natural gas pipelines by diameter (default) | Pipe diameter (`PIPE_DIAMETER_MM`) in four classes: under 100 mm, 100 to 300 mm, 300 to 600 mm and 600 mm or more, drawn darker and wider as they grow. Grey where the diameter is missing (-999). |
| Oil and natural gas pipelines by status | OGIM's standardized status (`OGIM_STATUS`, the authors' bins of the source's own `FAC_STATUS`), one colour per status: greens operating or producing, yellows planned, reds inactive or abandoned, grey `N/A`. |
| Oil and natural gas pipelines by data quality score | OGIM's aggregate data quality score (`AGGREGATE_QUALITY_SCORE`, 0 to 1) in four classes: under 0.5, 0.5 to 0.75, 0.75 to 0.9, and 0.9 or more; red is lowest. |

The data browser draws a legend only for polygon layers; the point and line styles are described here.

## Schema

Shared with the other layers, described in the root README's [core columns](../README.md#core-columns): `OGIM_ID`, `CATEGORY`, `REGION`, `COUNTRY`, `STATE_PROV`, `SRC_REF_ID`, `SRC_DATE`, `ON_OFFSHORE`, `FAC_NAME`, `FAC_ID`, `FAC_TYPE`, `FAC_STATUS`, `OGIM_STATUS`, `OPERATOR`, `INSTALL_DATE`, `COMMODITY`, `ATTRIBUTE_SCORE`, `DATA_SOURCE_SCORE`, `UPDATE_FREQUENCY_SCORE`, `AGGREGATE_QUALITY_SCORE`. This layer's own columns:

| Column | Type | Description |
|---|---|---|
| `LIQ_CAPACITY_BPD` | float64 | README: "Facility capacity for O&G liquids, in barrels per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `LIQ_THROUGHPUT_BPD` | float64 | README: "Facility throughput for O&G liquids, in barrels per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `GAS_CAPACITY_MMCFD` | float64 | README: "Facility capacity for natural gas, in million cubic ft. per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `GAS_THROUGHPUT_MMCFD` | float64 | README: "Facility througput [sic] for natural gas, in million cubic ft. per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `PIPE_DIAMETER_MM` | float64 | README: "Pipeline diameter in millimeters." Missing values are -999 (README: "-999 to numerical attributes"). |
| `PIPE_LENGTH_KM` | float64 | README: "Length of pipeline feature in kilometers." "Pipeline length is calculated for each feature in GIS by the OGIM authors, even if the original data source reports a length." |
| `PIPE_MATERIAL` | string | README: "Material that pipeline is made of." Free text (the README lists the type as float; the values are text). Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `geometry` | binary | The MultiLineString, MultiLineString Z geometry, WKB, in OGC:CRS84 (longitude, latitude: the GeoPackage's EPSG:4326 in the order it stores), unchanged. Some geometries carry a Z coordinate, copied as published; EDF's README does not describe it. |
| `bbox` | struct | Added by this mirror. The feature's bounding box (GeoParquet 1.1 covering), for fast spatial filters. |

## Provenance

- Source: [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content), layer `Oil_and_Natural_Gas_Pipelines`, from [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991) (DOI [10.5281/zenodo.24505991](https://doi.org/10.5281/zenodo.24505991), published 2026-11-24). Zenodo MD5 `478d2f29a562cff35c3a477ff36d679b`, sha256 `c782abe323389ad98e7eb168deea1e618a32f7d944ba0d977af90df0240538d6`. The layer's GeoPackage `last_change` is 2026-09-17T18:01:18.611Z.
- Conversion: [`tools/build_data.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/build_data.py), with DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped (`OGIM_ID` is the key); geometry unchanged; rows in Hilbert order; PMTiles by tippecanoe.
- Metadata last regenerated: 2026-12-25T09:15:17Z. A weekly job asks Zenodo for a newer OGIM version ([`tools/sync.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/sync.py)).

## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
