# OGIM: oil and natural gas fields

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/fields/collection.json) · [Source repository](https://github.com/portolan-mirrors/ogim) · [Report a problem](https://github.com/portolan-mirrors/ogim/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ogim)

EDF's description of the layer: "a surface area above a particular pool of oil/gas reserves, where exploration or extraction occurs." The layer `Oil_and_Natural_Gas_Fields` of the [OGIM database](https://zenodo.org/records/24505991) v3.1, by EDF and MethaneSAT, as GeoParquet with PMTiles. Every attribute is kept as published, including OGIM's missing-value codes (`N/A`, -999, 1900-01-01). CC BY 4.0. Read the [agent guide](AGENTS.md) before you query.

## What the data shows

This version has **17,742 records** (`table:row_count`) in 85 values of `COUNTRY`; the most are in UNITED STATES OF AMERICA (8,213), CANADA (1,633), RUSSIAN FEDERATION (1,049), MEXICO (852), EGYPT (779), LIBYA (743), UNITED KINGDOM (555), NETHERLANDS (545). Source dates (`SRC_DATE`) run from 2005-05-20 to 2025-02-04.

## Sources and dates

Where the records come from, measured at build time: `SRC_REF_ID` joined to the [data-catalog](../data-catalog/README.md) collection, and the range of `SRC_DATE` (the publication date of the original source) in each group. A comma-separated `SRC_REF_ID` means the attributes came from several sources.

| `SRC_REF_ID` | Source (`SRC_NAME`, publication year) | `SRC_DATE` | Records |
|---|---|---|---|
| 143,144,145 | U.S. ENERGY INFORMATION ADMINISTRATION (2005); U.S. ENERGY INFORMATION ADMINISTRATION (2005); U.S. ENERGY INFORMATION ADMINISTRATION (2005) | 2005-05-20 | 8,219 |
| 22 | OIL AND GAS INFRASTRUCTURE WEBSITE (2014) | 2014-01-01 | 2,740 |
| 166 | ARCGIS ONLINE (2017) | 2017-06-24 | 1,825 |
| 181 | GIS LAB USER FORUM (2016) | 2016-08-01 | 1,057 |
| 47 | SASKATCHEWAN MINING AND PETROLEUM ATLAS (2025) | 2025-02-04 | 825 |
| 35 | BRITISH COLUMBIA ENERGY REGULATOR (2023) | 2023-12-14 | 572 |
| 34 | NETHERLANDS OIL AND GAS PORTAL (2025) | 2025-02-01 | 559 |
| 264 | NORTH SEA TRANSITION AUTHORITY (2025) | 2025-02-02 | 479 |
| 233 | COMISIÓN NACIONAL DE HIDROCARBUROS (2024) | 2024-01-01 | 477 |
| 232 | COMISIÓN NACIONAL DE HIDROCARBUROS (2024) | 2024-06-24 | 388 |
| 55 | GOVERNMENT OF MANITOBA (2024) | 2024-10-21 | 203 |
| 36 | MINISTERO DELLA TRANSIZIONE ECOLOGIC (2025) | 2025-01-31 | 173 |

4 more source combinations hold the other 225 records; the agent guide's source recipe counts records per source.

## Quickstart

DuckDB, straight from the bucket. More recipes, and the quirks a query will hit, are in the
[agent guide](AGENTS.md).

```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/fields/fields.parquet')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 5;
```

## Files

| Asset | File |
|---|---|
| GeoParquet | [`fields.parquet`](https://data.source.coop/portolan-mirrors/ogim/fields/fields.parquet) |
| PMTiles | [`fields.pmtiles`](https://data.source.coop/portolan-mirrors/ogim/fields/fields.pmtiles) |
| Source GeoPackage (every layer) | [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content) |
| EDF's v2.7 README and schema | [PDF](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf) |

## Styles

| Style | What it shows |
|---|---|
| Oil and natural gas fields by source date (default) | How old the record's source is: the year of `SRC_DATE`, the publication date of the original data source, in four classes (before 2015, 2015 to 2019, 2020 to 2023, 2024 or later); brown is oldest. |
| Oil and natural gas fields onshore or offshore | Onshore, offshore, or both (`ON_OFFSHORE`): tan onshore, blue offshore, green both. |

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
| `NAME` | string | README: "The name of the basin, field, or license block." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `RESERVOIR_TYPE` | string | README: "Hydrocarbon(s) produced by the reservoir, OR the phase of production the reservoir is in." Free text, not standardized (`OIL FIELD` and `OIL FIELDS` both occur). Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `OPERATOR` | string | README: "Name of the asset's operator, according to the orginal [sic] source at time of publication." Not standardized: "No modifications have been made to standardize operator names or associate subsidiaries with parent companies." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `AREA_KM2` | float64 | README: "Area of polygon in sq. kilometers." "Area is calculated for each feature in GIS by the OGIM authors, even if the original data source reports an area." An integer in the basins layer, a real number elsewhere. |
| `geometry` | binary | The MultiPolygon, MultiPolygon Z geometry, WKB, in OGC:CRS84 (longitude, latitude: the GeoPackage's EPSG:4326 in the order it stores), unchanged. Some geometries carry a Z coordinate, copied as published; EDF's README does not describe it. |
| `bbox` | struct | Added by this mirror. The feature's bounding box (GeoParquet 1.1 covering), for fast spatial filters. |

## Provenance

- Source: [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content), layer `Oil_and_Natural_Gas_Fields`, from [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991) (DOI [10.5281/zenodo.24505991](https://doi.org/10.5281/zenodo.24505991), published 2026-11-24). Zenodo MD5 `478d2f29a562cff35c3a477ff36d679b`, sha256 `c782abe323389ad98e7eb168deea1e618a32f7d944ba0d977af90df0240538d6`. The layer's GeoPackage `last_change` is 2026-09-17T17:59:06.889Z.
- Conversion: [`tools/build_data.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/build_data.py), with DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped (`OGIM_ID` is the key); geometry unchanged; rows in Hilbert order; PMTiles by tippecanoe.
- Metadata last regenerated: 2026-12-25T09:15:17Z. A weekly job asks Zenodo for a newer OGIM version ([`tools/sync.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/sync.py)).

## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
