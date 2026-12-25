# OGIM: oil and natural gas wells

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/wells/collection.json) · [Source repository](https://github.com/portolan-mirrors/ogim) · [Report a problem](https://github.com/portolan-mirrors/ogim/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ogim)

EDF's description of the layer: "contains point locations of O&G wellheads. Wellheads are located on well sites and each well site may have one or multiple wellheads. Wellheads may produce oil, gas, or both. The facility status attribute indicates the operating status of each wellhead. Other well types that assist with O&G operations (e.g., water injection, salt injection) are included in this layer, and are indicated by their FAC_TYPE attribute where available." The layer `Oil_and_Natural_Gas_Wells` of the [OGIM database](https://zenodo.org/records/24505991) v3.1, by EDF and MethaneSAT, as GeoParquet with PMTiles. Every attribute is kept as published, including OGIM's missing-value codes (`N/A`, -999, 1900-01-01). CC BY 4.0. Read the [agent guide](AGENTS.md) before you query.

## What the data shows

This version has **4,537,369 records** (`table:row_count`) in 27 values of `COUNTRY`; the most are in UNITED STATES OF AMERICA (3,550,528), CANADA (684,975), ARGENTINA (84,480), MEXICO (34,274), BRAZIL (30,880), AUSTRALIA (28,620), COLOMBIA (25,013), VENEZUELA (20,697). Source dates (`SRC_DATE`) run from 2014-01-01 to 2025-02-10. Every `LATITUDE`/`LONGITUDE` pair lies on the geometry (measured: distance 0).

## Sources and dates

Where the records come from, measured at build time: `SRC_REF_ID` joined to the [data-catalog](../data-catalog/README.md) collection, and the range of `SRC_DATE` (the publication date of the original source) in each group. A comma-separated `SRC_REF_ID` means the attributes came from several sources.

| `SRC_REF_ID` | Source (`SRC_NAME`, publication year) | `SRC_DATE` | Records |
|---|---|---|---|
| 217 | TEXAS RAILROAD COMMISSION (2025) | 2025-01-29 | 970,144 |
| 1,2,3 | ALBERTA ENERGY REGULATOR (2025); ALBERTA ENERGY REGULATOR (2025); PETRINEX (AB FACILITY INFRASTRUCTURE DATASET) (2025) | 2025-02-03 | 478,663 |
| 259 | OKLAHOMA CORPORATION COMMISSION (2025) | 2025-02-01 | 403,968 |
| 192 | KANSAS GEOLOGICAL SURVEY, UNIVERSITY OF KANSAS (2025) | 2025-02-03 | 403,635 |
| 213 | OHIO DEPARTMENT OF NATURAL RESOURCES (2025) | 2025-01-23 | 236,057 |
| 188 | CALGEM GIS MAPPING (2025) | 2025-02-02 | 230,673 |
| 194 | LOUSIANA DEPARTMENT OF NATURAL RESOURCES (2025) | 2025-02-03 | 205,890 |
| 220 | WYOMING OIL AND GAS CONSERVATION COMISSIONS (2025) | 2025-01-03 | 197,753 |
| 39 | SASKATCHEWAN MINING AND PETROLEUM ATLAS (2025) | 2025-01-30 | 136,395 |
| 210 | NEW MEXICO ENERGY, MINERALS AND NATURAL RESOURCES DEPARTMENT (2025) | 2025-02-02 | 120,507 |
| 193 | KENTUCKY GEOLOGICAL SURVEY, UNIVERSITY OF KENTUCKY (2024) | 2024-12-23 | 120,395 |
| 215 | PENNSYLVANIA DEPARTMENT OF ENVIRONMENTAL PROTECTION (2023) | 2023-12-01 | 106,409 |

52 more source combinations hold the other 926,880 records; the [catalog guide](../AGENTS.md#joining-records-to-their-sources) counts records per source.

## Quickstart

DuckDB, straight from the bucket. More recipes, and the quirks a query will hit, are in the
[agent guide](AGENTS.md).

```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 5;
```

## Files

| Asset | File |
|---|---|
| GeoParquet | [`wells.parquet`](https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet) |
| PMTiles | [`wells.pmtiles`](https://data.source.coop/portolan-mirrors/ogim/wells/wells.pmtiles) |
| Source GeoPackage (every layer) | [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content) |
| EDF's v2.7 README and schema | [PDF](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf) |

## Styles

| Style | What it shows |
|---|---|
| Oil and natural gas wells by status (default) | OGIM's standardized status (`OGIM_STATUS`, the authors' bins of the source's own `FAC_STATUS`), one colour per status: greens operating or producing, yellows planned, reds inactive or abandoned, grey `N/A`. |
| Oil and natural gas wells by drilling direction | Drilling direction (`DRILL_TYPE`) as the source reports it: vertical and conventional in blues, horizontal red, directional, slant and deviated in oranges, grey for `N/A` and rarer values. |
| Oil and natural gas wells by data quality score | OGIM's aggregate data quality score (`AGGREGATE_QUALITY_SCORE`, 0 to 1) in four classes: under 0.5, 0.5 to 0.75, 0.75 to 0.9, and 0.9 or more; red is lowest. |

The data browser draws a legend only for polygon layers; the point and line styles are described here.

## Schema

Shared with the other layers, described in the root README's [core columns](../README.md#core-columns): `OGIM_ID`, `CATEGORY`, `REGION`, `COUNTRY`, `STATE_PROV`, `SRC_REF_ID`, `SRC_DATE`, `ON_OFFSHORE`, `FAC_NAME`, `FAC_ID`, `FAC_TYPE`, `FAC_STATUS`, `OGIM_STATUS`, `OPERATOR`, `LATITUDE`, `LONGITUDE`, `ATTRIBUTE_SCORE`, `DATA_SOURCE_SCORE`, `UPDATE_FREQUENCY_SCORE`, `AGGREGATE_QUALITY_SCORE`. This layer's own columns:

| Column | Type | Description |
|---|---|---|
| `DRILL_TYPE` | string | README: "Drilling direction of the well." The README: "‘Conventional’ indicates a vertical well; ‘Unconventional’ indicates a horizontal or hydraulic fracturing well." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `SPUD_DATE` | string | README: "Date that well was first spudded (i.e., drilling began)". Text, YYYY-MM-DD. Missing dates are 1900-01-01 (README: "a generic date of “1900-01-01” to date/datetime attributes"); an incomplete source date is filled with 01 (README: "if a source indicates a facility was installed in the year 2017, we record this date as “2017-01-01.”"). A few rows hold 1899 dates, copied as published. |
| `COMP_DATE` | string | README: "Date that well construction was completed". Text, YYYY-MM-DD. Missing dates are 1900-01-01 (README: "a generic date of “1900-01-01” to date/datetime attributes"); an incomplete source date is filled with 01 (README: "if a source indicates a facility was installed in the year 2017, we record this date as “2017-01-01.”"). Some rows hold 1899-12-30, a spreadsheet zero date, copied as published. |
| `geometry` | binary | The Point geometry, WKB, in OGC:CRS84 (longitude, latitude: the GeoPackage's EPSG:4326 in the order it stores), unchanged. |
| `bbox` | struct | Added by this mirror. The feature's bounding box (GeoParquet 1.1 covering), for fast spatial filters. |

## Provenance

- Source: [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content), layer `Oil_and_Natural_Gas_Wells`, from [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991) (DOI [10.5281/zenodo.24505991](https://doi.org/10.5281/zenodo.24505991), published 2026-11-24). Zenodo MD5 `478d2f29a562cff35c3a477ff36d679b`, sha256 `c782abe323389ad98e7eb168deea1e618a32f7d944ba0d977af90df0240538d6`. The layer's GeoPackage `last_change` is 2026-09-17T18:04:54.018Z.
- Conversion: [`tools/build_data.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/build_data.py), with DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped (`OGIM_ID` is the key); geometry unchanged; rows in Hilbert order; PMTiles by tippecanoe.
- Metadata last regenerated: 2026-12-25T09:15:17Z. A weekly job asks Zenodo for a newer OGIM version ([`tools/sync.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/sync.py)).

## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
