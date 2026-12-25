# OGIM: natural gas flaring detections (VIIRS)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/flaring-detections/collection.json) · [Source repository](https://github.com/portolan-mirrors/ogim) · [Report a problem](https://github.com/portolan-mirrors/ogim/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ogim)

EDF's description of the layer: "locations of a facility or cluster of facilities where natural gas flaring has been detected based on observations from the Visible Infrared Imaging Radiometer Suite (VIIRS) satellite instrument. Gas flaring can occur at a wide variety of oil and gas facilities, including well sites, offshore platforms, compressor stations, processing plants, refineries and LNG facilities." The layer `Natural_Gas_Flaring_Detections` of the [OGIM database](https://zenodo.org/records/24505991) v3.1, by EDF and MethaneSAT, as GeoParquet with PMTiles. Every attribute is kept as published, including OGIM's missing-value codes (`N/A`, -999, 1900-01-01). CC BY 4.0. Read the [agent guide](AGENTS.md) before you query.

## What the data shows

This version has **27,364 records** (`table:row_count`) in 101 values of `COUNTRY`; the most are in UNITED STATES OF AMERICA (11,691), RUSSIAN FEDERATION (3,502), CHINA (2,469), CANADA (1,578), IRAN (545), SAUDI ARABIA (510), ALGERIA (498), NIGERIA (476). Source dates (`SRC_DATE`) run from 2026-09-14 to 2026-09-14. Every `LATITUDE`/`LONGITUDE` pair lies on the geometry (measured: distance 0).

## Sources and dates

Where the records come from, measured at build time: `SRC_REF_ID` joined to the [data-catalog](../data-catalog/README.md) collection, and the range of `SRC_DATE` (the publication date of the original source) in each group. A comma-separated `SRC_REF_ID` means the attributes came from several sources.

| `SRC_REF_ID` | Source (`SRC_NAME`, publication year) | `SRC_DATE` | Records |
|---|---|---|---|
| 301 | GLOBAL GAS FLARING DATA (2025) | 2026-09-14 | 27,364 |

## Quickstart

DuckDB, straight from the bucket. More recipes, and the quirks a query will hit, are in the
[agent guide](AGENTS.md).

```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/flaring-detections/flaring-detections.parquet')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 5;
```

## Files

| Asset | File |
|---|---|
| GeoParquet | [`flaring-detections.parquet`](https://data.source.coop/portolan-mirrors/ogim/flaring-detections/flaring-detections.parquet) |
| PMTiles | [`flaring-detections.pmtiles`](https://data.source.coop/portolan-mirrors/ogim/flaring-detections/flaring-detections.pmtiles) |
| Source GeoPackage (every layer) | [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content) |
| EDF's v2.7 README and schema | [PDF](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf) |

## Styles

| Style | What it shows |
|---|---|
| Natural gas flaring detections (VIIRS) by gas flared in 2025 (default) | Estimated gas flared in 2025 (`MMCF_2025`, million cubic feet) in four classes: under 10, 10 to 100, 100 to 1,000, and 1,000 or more, drawn larger as they grow. Grey where nothing was detected in 2025. |
| Natural gas flaring detections (VIIRS) by flare type | The type of the flaring site (`FAC_TYPE`): oil in orange, gas in blue, LNG in purple, grey for `N/A`. |

The data browser draws a legend only for polygon layers; the point and line styles are described here.

## Schema

| Column | Type | Description |
|---|---|---|
| `OGIM_ID` | int64 | README: "Unique identifier for each record in the geopackage. Values do not repeat across infrastructure categories." EDF does not say whether an id is kept from one OGIM version to the next. |
| `CATEGORY` | string | README: "Category of O&G infrastructure to which the record belongs." One value per collection. |
| `REGION` | string | README: "World region in which the record lies. When possible, region aligns with the IEA's Energy Region classifications." |
| `COUNTRY` | string | README: "Country in which the record resides. Where possible, country name matches the UN Member State list." Lines and polygons in two or more countries list them comma-separated, in alphabetical order (README). |
| `STATE_PROV` | string | README: "State or province in which the record resides." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `SRC_REF_ID` | int64 | README: "ID number(s) linking the record to its corresponding source in the “Data_Catalog” table." Text; several ids are comma-separated (with or without a space) when attributes came from different sources. Join to `SRC_ID` in the data-catalog collection (see the agent guide). |
| `SRC_DATE` | string | README: "Publication date of the record's original data source". When attributes came from two or more sources, "the most recent source date is listed". Text, YYYY-MM-DD. Missing dates are 1900-01-01 (README: "a generic date of “1900-01-01” to date/datetime attributes"); an incomplete source date is filled with 01 (README: "if a source indicates a facility was installed in the year 2017, we record this date as “2017-01-01.”"). |
| `ON_OFFSHORE` | string | README: "Indicates whether the record lies onshore, offshore, or both." `ONSHORE`, `OFFSHORE` or `ONSHORE, OFFSHORE` (lines and polygons only). |
| `FAC_NAME` | string | README: "Name of the infrastructure asset." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `FAC_ID` | string | README: "Unique ID used by the original source agency to identify the infrastructure asset." Not unique in OGIM. Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `FAC_TYPE` | string | README: "Detailed information on type of facility." Free text. Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `FAC_STATUS` | string | README: "Operational status of the infrastructure asset, according to the original source." The README: "FAC_STATUS of “N/A” cannot be assumed to mean active or inactive." |
| `OGIM_STATUS` | string | README: "Standardized version of FAC_STATUS, created by the OGIM authors to “bin” statuses reported by the original source into categories." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `OPERATOR` | string | README: "Name of the asset's operator, according to the orginal [sic] source at time of publication." Not standardized: "No modifications have been made to standardize operator names or associate subsidiaries with parent companies." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `MMCF_2012` | float64 | Estimated gas flared at this location in 2012, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2013` | float64 | Estimated gas flared at this location in 2013, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2014` | float64 | Estimated gas flared at this location in 2014, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2015` | float64 | Estimated gas flared at this location in 2015, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2016` | float64 | Estimated gas flared at this location in 2016, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2017` | float64 | Estimated gas flared at this location in 2017, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2018` | float64 | Estimated gas flared at this location in 2018, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2019` | float64 | Estimated gas flared at this location in 2019, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2020` | float64 | Estimated gas flared at this location in 2020, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2021` | float64 | Estimated gas flared at this location in 2021, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2022` | float64 | Estimated gas flared at this location in 2022, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2023` | float64 | Estimated gas flared at this location in 2023, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2024` | float64 | Estimated gas flared at this location in 2024, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `MMCF_2025` | float64 | Estimated gas flared at this location in 2025, million cubic feet (MMcf), from VIIRS detections (Data_Catalog source 301: "global gas flaring data derived from VIIRS satellite observations (Earth Observation Group, Colorado School of Mines) for the years 2012 to 2025"). Added in OGIM v3; 0 where nothing was detected that year. |
| `LATITUDE` | float64 | README: "Latitude of Point features in decimal degrees." Copied as published; the collection README gives how far it sits from the geometry. |
| `LONGITUDE` | float64 | README: "Longitude of Point features in decimal degrees." Copied as published; the collection README gives how far it sits from the geometry. |
| `geometry` | binary | The Point geometry, WKB, in OGC:CRS84 (longitude, latitude: the GeoPackage's EPSG:4326 in the order it stores), unchanged. |
| `bbox` | struct | Added by this mirror. The feature's bounding box (GeoParquet 1.1 covering), for fast spatial filters. |

## Provenance

- Source: [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content), layer `Natural_Gas_Flaring_Detections`, from [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991) (DOI [10.5281/zenodo.24505991](https://doi.org/10.5281/zenodo.24505991), published 2026-11-24). Zenodo MD5 `478d2f29a562cff35c3a477ff36d679b`, sha256 `c782abe323389ad98e7eb168deea1e618a32f7d944ba0d977af90df0240538d6`. The layer's GeoPackage `last_change` is 2026-09-17T17:56:12.261Z.
- Conversion: [`tools/build_data.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/build_data.py), with DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped (`OGIM_ID` is the key); geometry unchanged; rows in Hilbert order; PMTiles by tippecanoe.
- Metadata last regenerated: 2026-12-25T09:15:17Z. A weekly job asks Zenodo for a newer OGIM version ([`tools/sync.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/sync.py)).

## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
