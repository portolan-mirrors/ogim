# OGIM: tank batteries

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/tank-batteries/collection.json) · [Source repository](https://github.com/portolan-mirrors/ogim) · [Report a problem](https://github.com/portolan-mirrors/ogim/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ogim)

EDF's description of the layer: "a system or group of storage tanks receiving oil and gas produced from one or multiple wellheads. May be located at a well site or at a major O&G gathering/processing facility (e.g., central gathering facility, compressor station and processing plant). Please note that many states and provinces do not publish locations of tank batteries; for this layer in particular, lack of tanks in O&G producing regions most likely implies a gap in reporting rather than the absence of infrastructure." The layer `Tank_Battery` of the [OGIM database](https://zenodo.org/records/24505991) v3.1, by EDF and MethaneSAT, as GeoParquet with PMTiles. Every attribute is kept as published, including OGIM's missing-value codes (`N/A`, -999, 1900-01-01). CC BY 4.0. Read the [agent guide](AGENTS.md) before you query.

## What the data shows

This version has **132,219 records** (`table:row_count`) in 5 values of `COUNTRY`: CANADA (105,007), CHINA (14,426), UNITED STATES OF AMERICA (6,353), ARGENTINA (6,246), MEXICO (187). Source dates (`SRC_DATE`) run from 2022-07-18 to 2025-02-03. Every `LATITUDE`/`LONGITUDE` pair lies on the geometry (measured: distance 0).

## Sources and dates

Where the records come from, measured at build time: `SRC_REF_ID` joined to the [data-catalog](../data-catalog/README.md) collection, and the range of `SRC_DATE` (the publication date of the original source) in each group. A comma-separated `SRC_REF_ID` means the attributes came from several sources.

| `SRC_REF_ID` | Source (`SRC_NAME`, publication year) | `SRC_DATE` | Records |
|---|---|---|---|
| 3,4 | PETRINEX (AB FACILITY INFRASTRUCTURE DATASET) (2025); ALBERTA ENERGY REGULATOR (2025) | 2025-02-03 | 99,360 |
| 242 | CHEN ET AL, 2024 (2024) | 2024-01-15 | 14,426 |
| 110 | ARGENTINA SECRETARÍA DE ENERGÍA (2025) | 2025-01-01 | 5,327 |
| 40,41,42,43 | GOVERNMENT OF SASKATCHEWAN (2022); GOVERNMENT OF SASKATCHEWAN (2025); GOVERNMENT OF SASKATCHEWAN (2025); GOVERNMENT OF SASKATCHEWAN (2025) | 2025-02-02 | 3,044 |
| 196 | COLORADO OIL AND GAS INFRASTRUCTURE SYSTEM (2025) | 2025-02-01 | 2,560 |
| 195 | MICHIGAN DEPARTMENT OF ENVIRONMENT, GREAT LAKES, AND ENERGY (2025) | 2025-02-02 | 2,280 |
| 26 | BRITISH COLUMBIA ENERGY REGULATOR (2025) | 2025-01-28 | 1,580 |
| 191 | INDIANA DEPARTMENT OF NATURAL RESOURCES DIVISION OF OIL AND GAS (2023) | 2023-05-18 | 1,247 |
| 52 | PETRINEX (MANITOBA) (2025) | 2025-02-02 | 1,023 |
| 109 | ARGENTINA SECRETARÍA DE ENERGÍA (2023) | 2023-05-02 | 919 |
| 244 | HOMELAND INFRASTRUCTURE FOUNDATION-LEVEL DATA (2022) | 2022-10-06 | 266 |
| 225 | COMISIÓN NACIONAL DE HIDROCARBUROS (2022) | 2022-07-18 | 187 |

## Quickstart

DuckDB, straight from the bucket. More recipes, and the quirks a query will hit, are in the
[agent guide](AGENTS.md).

```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/tank-batteries/tank-batteries.parquet')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 5;
```

## Files

| Asset | File |
|---|---|
| GeoParquet | [`tank-batteries.parquet`](https://data.source.coop/portolan-mirrors/ogim/tank-batteries/tank-batteries.parquet) |
| PMTiles | [`tank-batteries.pmtiles`](https://data.source.coop/portolan-mirrors/ogim/tank-batteries/tank-batteries.pmtiles) |
| Source GeoPackage (every layer) | [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content) |
| EDF's v2.7 README and schema | [PDF](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf) |

## Styles

| Style | What it shows |
|---|---|
| Tank batteries by status (default) | OGIM's standardized status (`OGIM_STATUS`, the authors' bins of the source's own `FAC_STATUS`), one colour per status: greens operating or producing, yellows planned, reds inactive or abandoned, grey `N/A`. |
| Tank batteries by data quality score | OGIM's aggregate data quality score (`AGGREGATE_QUALITY_SCORE`, 0 to 1) in four classes: under 0.5, 0.5 to 0.75, 0.75 to 0.9, and 0.9 or more; red is lowest. |

The data browser draws a legend only for polygon layers; the point and line styles are described here.

## Schema

| Column | Type | Description |
|---|---|---|
| `OGIM_ID` | int64 | README: "Unique identifier for each record in the geopackage. Values do not repeat across infrastructure categories." EDF does not say whether an id is kept from one OGIM version to the next. |
| `CATEGORY` | string | README: "Category of O&G infrastructure to which the record belongs." One value per collection. |
| `REGION` | string | README: "World region in which the record lies. When possible, region aligns with the IEA's Energy Region classifications." |
| `COUNTRY` | string | README: "Country in which the record resides. Where possible, country name matches the UN Member State list." Lines and polygons in two or more countries list them comma-separated, in alphabetical order (README). |
| `STATE_PROV` | string | README: "State or province in which the record resides." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `SRC_REF_ID` | string | README: "ID number(s) linking the record to its corresponding source in the “Data_Catalog” table." Text; several ids are comma-separated (with or without a space) when attributes came from different sources. Join to `SRC_ID` in the data-catalog collection (see the agent guide). |
| `SRC_DATE` | string | README: "Publication date of the record's original data source". When attributes came from two or more sources, "the most recent source date is listed". Text, YYYY-MM-DD. Missing dates are 1900-01-01 (README: "a generic date of “1900-01-01” to date/datetime attributes"); an incomplete source date is filled with 01 (README: "if a source indicates a facility was installed in the year 2017, we record this date as “2017-01-01.”"). |
| `ON_OFFSHORE` | string | README: "Indicates whether the record lies onshore, offshore, or both." `ONSHORE`, `OFFSHORE` or `ONSHORE, OFFSHORE` (lines and polygons only). |
| `FAC_NAME` | string | README: "Name of the infrastructure asset." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `FAC_ID` | string | README: "Unique ID used by the original source agency to identify the infrastructure asset." Not unique in OGIM. Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `FAC_TYPE` | string | README: "Detailed information on type of facility." Free text. Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `FAC_STATUS` | string | README: "Operational status of the infrastructure asset, according to the original source." The README: "FAC_STATUS of “N/A” cannot be assumed to mean active or inactive." |
| `OGIM_STATUS` | string | README: "Standardized version of FAC_STATUS, created by the OGIM authors to “bin” statuses reported by the original source into categories." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `OPERATOR` | string | README: "Name of the asset's operator, according to the orginal [sic] source at time of publication." Not standardized: "No modifications have been made to standardize operator names or associate subsidiaries with parent companies." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `INSTALL_DATE` | string | README (as `INSTL_DATE`): "Date the facility or asset was installed". Text, YYYY-MM-DD. Missing dates are 1900-01-01 (README: "a generic date of “1900-01-01” to date/datetime attributes"); an incomplete source date is filled with 01 (README: "if a source indicates a facility was installed in the year 2017, we record this date as “2017-01-01.”"). |
| `COMMODITY` | string | README: "Hydrocarbon(s) contained in the infrastructure." Free text. Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `LIQ_CAPACITY_BPD` | float64 | README: "Facility capacity for O&G liquids, in barrels per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `LIQ_THROUGHPUT_BPD` | float64 | README: "Facility throughput for O&G liquids, in barrels per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `GAS_CAPACITY_MMCFD` | float64 | README: "Facility capacity for natural gas, in million cubic ft. per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `GAS_THROUGHPUT_MMCFD` | float64 | README: "Facility througput [sic] for natural gas, in million cubic ft. per day." Missing values are -999 (README: "-999 to numerical attributes"). |
| `NUM_STORAGE_TANKS` | int64 | README: "Number of storage tanks at the facility." Missing values are -999 (README: "-999 to numerical attributes"). |
| `LATITUDE` | float64 | README: "Latitude of Point features in decimal degrees." Copied as published; the collection README gives how far it sits from the geometry. |
| `LONGITUDE` | float64 | README: "Longitude of Point features in decimal degrees." Copied as published; the collection README gives how far it sits from the geometry. |
| `ATTRIBUTE_SCORE` | int64 | Attribute richness score, an integer from 0 to 6. Added in OGIM v3; EDF has not yet published a definition (the v3 article is in review). The 2023 article (section 2.3) describes the v2 scores; see the agent guide. |
| `DATA_SOURCE_SCORE` | float64 | Source reliability score, 1 to 5 (5 most reliable in the 2023 article's scheme). Added in OGIM v3; EDF has not yet published a definition (the v3 article is in review). The 2023 article (section 2.3) describes the v2 scores; see the agent guide. |
| `UPDATE_FREQUENCY_SCORE` | float64 | Update frequency score, 1 to 5 (5 for sources updated daily to monthly in the 2023 article's scheme). Added in OGIM v3; EDF has not yet published a definition (the v3 article is in review). The 2023 article (section 2.3) describes the v2 scores; see the agent guide. |
| `AGGREGATE_QUALITY_SCORE` | float64 | Normalized aggregate data quality score, 0 to 1 (higher is better). In this release it equals the mean of ATTRIBUTE_SCORE/6, (DATA_SOURCE_SCORE-1)/4 and (UPDATE_FREQUENCY_SCORE-1)/4, derived here from the values (a claim check in the agent guide tests it). Added in OGIM v3; EDF has not yet published a definition (the v3 article is in review). The 2023 article (section 2.3) describes the v2 scores; see the agent guide. |
| `geometry` | binary | The Point geometry, WKB, in OGC:CRS84 (longitude, latitude: the GeoPackage's EPSG:4326 in the order it stores), unchanged. |
| `bbox` | struct | Added by this mirror. The feature's bounding box (GeoParquet 1.1 covering), for fast spatial filters. |

## Provenance

- Source: [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content), layer `Tank_Battery`, from [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991) (DOI [10.5281/zenodo.24505991](https://doi.org/10.5281/zenodo.24505991), published 2026-11-24). Zenodo MD5 `478d2f29a562cff35c3a477ff36d679b`, sha256 `c782abe323389ad98e7eb168deea1e618a32f7d944ba0d977af90df0240538d6`. The layer's GeoPackage `last_change` is 2026-09-17T18:07:05.900Z.
- Conversion: [`tools/build_data.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/build_data.py), with DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped (`OGIM_ID` is the key); geometry unchanged; rows in Hilbert order; PMTiles by tippecanoe.
- Metadata last regenerated: 2026-12-25T09:15:17Z. A weekly job asks Zenodo for a newer OGIM version ([`tools/sync.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/sync.py)).

## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
