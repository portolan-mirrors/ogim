# OGIM: oil and natural gas production (United States, 2022)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/production/collection.json) · [Source repository](https://github.com/portolan-mirrors/ogim) · [Report a problem](https://github.com/portolan-mirrors/ogim/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ogim)

The layer `Oil_and_Natural_Gas_Production` of the [OGIM database](https://zenodo.org/records/24505991) v3.1, by EDF and MethaneSAT, as GeoParquet with PMTiles. Every attribute is kept as published, including OGIM's missing-value codes (`N/A`, -999, 1900-01-01). CC BY 4.0. Read the [agent guide](AGENTS.md) before you query.

## What the data shows

This version has **870,921 records** (`table:row_count`) in 1 value of `COUNTRY`: UNITED STATES OF AMERICA (870,921). Source dates (`SRC_DATE`) run from 2021-12-01 to 2024-10-17. Every `LATITUDE`/`LONGITUDE` pair lies on the geometry (measured: distance 0).

## Sources and dates

Where the records come from, measured at build time: `SRC_REF_ID` joined to the [data-catalog](../data-catalog/README.md) collection, and the range of `SRC_DATE` (the publication date of the original source) in each group. A comma-separated `SRC_REF_ID` means the attributes came from several sources.

| `SRC_REF_ID` | Source (`SRC_NAME`, publication year) | `SRC_DATE` | Records |
|---|---|---|---|
| 252 | TEXAS RAILROAD COMMISSION (2024) | 2024-10-17 | 233,909 |
| 215 | PENNSYLVANIA DEPARTMENT OF ENVIRONMENTAL PROTECTION (2023) | 2023-12-01 | 90,738 |
| 188, 247 | CALGEM GIS MAPPING (2025); CALGEM WELLSTAR (2024) | 2024-09-30 | 80,890 |
| 213 | OHIO DEPARTMENT OF NATURAL RESOURCES (2025) | 2024-10-11 | 63,463 |
| 151, 152 | WEST VIRGINIA DEPARTMENT OF ENVIRONMENTAL PROTECTION (2021); WEST VIRGINIA DEPARTMENT OF ENVIRONMENTAL PROTECTION (2021) | 2021-12-01 | 62,603 |
| 254 | OKLAHOMA TAX COMMISSION (2024) | 2024-10-10 | 52,841 |
| 156, 210 | NEW MEXICO OIL CONSERVATION DIVISION (2024); NEW MEXICO ENERGY, MINERALS AND NATURAL RESOURCES DEPARTMENT (2025) | 2024-08-15 | 52,649 |
| 189, 248 | COLORADO OIL AND GAS CONSERVATION COMMISSION (2025); COLORADO ENERGY & CARBON MANAGEMENT COMMISSION (2024) | 2024-10-14 | 49,211 |
| 201 | WYOMING OIL AND GAS CONSERVATION COMMISSION (2024) | 2024-09-01 | 42,140 |
| 192, 249 | KANSAS GEOLOGICAL SURVEY, UNIVERSITY OF KANSAS (2025); KANSAS GEOLOGICAL SURVEY, UNIVERSITY OF KANSAS (2024) | 2024-09-25 | 34,543 |
| 200 | NORTH DAKOTA MINERAL RESOURCES, OIL AND GAS DIVISION (2024) | 2024-09-01 | 19,942 |
| 202, 218 | UTAH DIVISION OF OIL, GAS AND MINING (2024); UTAH DIVISION OF OIL, GAS AND MINING (2025) | 2024-10-17 | 13,977 |

8 more source combinations hold the other 74,015 records; the [catalog guide](../AGENTS.md#joining-records-to-their-sources) counts records per source.

## Quickstart

DuckDB, straight from the bucket. More recipes, and the quirks a query will hit, are in the
[agent guide](AGENTS.md).

```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/production/production.parquet')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 5;
```

## Files

| Asset | File |
|---|---|
| GeoParquet | [`production.parquet`](https://data.source.coop/portolan-mirrors/ogim/production/production.parquet) |
| PMTiles | [`production.pmtiles`](https://data.source.coop/portolan-mirrors/ogim/production/production.pmtiles) |
| Source GeoPackage (every layer) | [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content) |
| EDF's v2.7 README and schema | [PDF](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf) |

## Styles

| Style | What it shows |
|---|---|
| Oil and natural gas production (United States, 2022) by gas produced (default) | Natural gas produced in the production year (`GAS_MCF`, thousand cubic feet) in four classes: under 1,000, 1,000 to 10,000, 10,000 to 100,000, and 100,000 or more. Grey where none is reported (0 or -999). |
| Oil and natural gas production (United States, 2022) by oil produced | Oil produced in the production year (`OIL_BBL`, barrels) in four classes: under 100, 100 to 1,000, 1,000 to 10,000, and 10,000 or more. Grey where none is reported (0 or -999). |
| Oil and natural gas production (United States, 2022) by reporting unit | What each production record's point stands for (`ENTITY_TYPE`): a well, a lease, or a production reporting unit. |

The data browser draws a legend only for polygon layers; the point and line styles are described here.

## Schema

Shared with the other layers, described in the root README's [core columns](../README.md#core-columns): `OGIM_ID`, `CATEGORY`, `COUNTRY`, `STATE_PROV`, `SRC_REF_ID`, `SRC_DATE`, `ON_OFFSHORE`, `FAC_NAME`, `FAC_ID`, `FAC_TYPE`, `FAC_STATUS`, `OPERATOR`, `LATITUDE`, `LONGITUDE`, `REGION`. This layer's own columns:

| Column | Type | Description |
|---|---|---|
| `SPUD_DATE` | string | README: "Date that well was first spudded (i.e., drilling began)". Text, YYYY-MM-DD. Missing dates are 1900-01-01 (README: "a generic date of “1900-01-01” to date/datetime attributes"); an incomplete source date is filled with 01 (README: "if a source indicates a facility was installed in the year 2017, we record this date as “2017-01-01.”"). A few rows hold 1899 dates, copied as published. |
| `COMP_DATE` | string | README: "Date that well construction was completed". Text, YYYY-MM-DD. Missing dates are 1900-01-01 (README: "a generic date of “1900-01-01” to date/datetime attributes"); an incomplete source date is filled with 01 (README: "if a source indicates a facility was installed in the year 2017, we record this date as “2017-01-01.”"). Some rows hold 1899-12-30, a spreadsheet zero date, copied as published. |
| `DRILL_TYPE` | string | README: "Drilling direction of the well." The README: "‘Conventional’ indicates a vertical well; ‘Unconventional’ indicates a horizontal or hydraulic fracturing well." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `OIL_BBL` | float64 | Oil produced in PROD_YEAR, barrels (the 2023 article converts production volumes to bbl). Added in OGIM v3 and not yet documented by EDF. Missing values are -999 (README: "-999 to numerical attributes"). |
| `GAS_MCF` | float64 | Natural gas produced in PROD_YEAR, thousand cubic feet (Mcf; the 2023 article converts gas volumes to Mcf). Added in OGIM v3 and not yet documented by EDF. Missing values are -999 (README: "-999 to numerical attributes"). |
| `WATER_BBL` | float64 | Produced water in PROD_YEAR, barrels. Added in OGIM v3 and not yet documented by EDF; -999 (missing) in every row of this release. Missing values are -999 (README: "-999 to numerical attributes"). |
| `CONDENSATE_BBL` | float64 | Condensate produced in PROD_YEAR, barrels. Added in OGIM v3 and not yet documented by EDF. Missing values are -999 (README: "-999 to numerical attributes"). |
| `PROD_DAYS` | int64 | Days of production reported for PROD_YEAR. Added in OGIM v3 and not yet documented by EDF; values run from 0 to 366. Missing values are -999 (README: "-999 to numerical attributes"). |
| `PROD_YEAR` | int64 | The year the production volumes cover. Added in OGIM v3. |
| `ENTITY_TYPE` | string | What a production record's location stands for: `WELL`, `LEASE` or `PRODUCTION REPORTING UNIT`. Added in OGIM v3 (the Zenodo record: production data "linked to well- or lease-level locations where available"). |
| `geometry` | binary | The Point geometry, WKB, in OGC:CRS84 (longitude, latitude: the GeoPackage's EPSG:4326 in the order it stores), unchanged. |
| `bbox` | struct | Added by this mirror. The feature's bounding box (GeoParquet 1.1 covering), for fast spatial filters. |

## Provenance

- Source: [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content), layer `Oil_and_Natural_Gas_Production`, from [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991) (DOI [10.5281/zenodo.24505991](https://doi.org/10.5281/zenodo.24505991), published 2026-11-24). Zenodo MD5 `478d2f29a562cff35c3a477ff36d679b`, sha256 `c782abe323389ad98e7eb168deea1e618a32f7d944ba0d977af90df0240538d6`. The layer's GeoPackage `last_change` is 2026-09-17T18:02:14.323Z.
- Conversion: [`tools/build_data.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/build_data.py), with DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped (`OGIM_ID` is the key); geometry unchanged; rows in Hilbert order; PMTiles by tippecanoe.
- Metadata last regenerated: 2026-12-25T09:15:17Z. A weekly job asks Zenodo for a newer OGIM version ([`tools/sync.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/sync.py)).

## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
