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
| Natural gas flaring detections (VIIRS) by gas flared in 2025 (default) | Gas flared in 2025 (`MMCF_2025`, million cubic feet) in four classes: under 10, 10 to 100, 100 to 1,000, and 1,000 or more, drawn larger as they grow. Grey where the 2025 volume is 0. |
| Natural gas flaring detections (VIIRS) by flare type | The type of the flaring site (`FAC_TYPE`): oil in orange, gas in blue, LNG in purple, grey for `N/A`. |

The data browser draws a legend only for polygon layers; the point and line styles are described here.

## Schema

Shared with the other layers, described in the root README's [core columns](../README.md#core-columns): `OGIM_ID`, `CATEGORY`, `REGION`, `COUNTRY`, `STATE_PROV`, `SRC_DATE`, `ON_OFFSHORE`, `FAC_NAME`, `FAC_ID`, `FAC_TYPE`, `FAC_STATUS`, `OGIM_STATUS`, `OPERATOR`, `LATITUDE`, `LONGITUDE`. This layer's own columns:

| Column | Type | Description |
|---|---|---|
| `SRC_REF_ID` | int64 | README: "ID number(s) linking the record to its corresponding source in the “Data_Catalog” table." An integer in this layer: one source per record; join it to `SRC_ID` in the data-catalog collection. |
| `MMCF_2012` | float64 | Gas flared at this location in 2012, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2013` | float64 | Gas flared at this location in 2013, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2014` | float64 | Gas flared at this location in 2014, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2015` | float64 | Gas flared at this location in 2015, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2016` | float64 | Gas flared at this location in 2016, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2017` | float64 | Gas flared at this location in 2017, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2018` | float64 | Gas flared at this location in 2018, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2019` | float64 | Gas flared at this location in 2019, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2020` | float64 | Gas flared at this location in 2020, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2021` | float64 | Gas flared at this location in 2021, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2022` | float64 | Gas flared at this location in 2022, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2023` | float64 | Gas flared at this location in 2023, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2024` | float64 | Gas flared at this location in 2024, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `MMCF_2025` | float64 | Gas flared at this location in 2025, in million cubic feet (MMcf, as the column name says). Added in OGIM v3 and not yet documented by EDF. The layer's source, Data_Catalog source 301 (GLOBAL GAS FLARING DATA, World Bank), notes that it derives from VIIRS satellite observations by the Earth Observation Group, Colorado School of Mines, for 2012 to 2025. A 0 is the published value; EDF does not say whether it means no flaring or no estimate. |
| `geometry` | binary | The Point geometry, WKB, in OGC:CRS84 (longitude, latitude: the GeoPackage's EPSG:4326 in the order it stores), unchanged. |
| `bbox` | struct | Added by this mirror. The feature's bounding box (GeoParquet 1.1 covering), for fast spatial filters. |

## Provenance

- Source: [`OGIM_v3.1.gpkg`](https://zenodo.org/api/records/24505991/files/OGIM_v3.1.gpkg/content), layer `Natural_Gas_Flaring_Detections`, from [OGIM v3.1 on Zenodo](https://zenodo.org/records/24505991) (DOI [10.5281/zenodo.24505991](https://doi.org/10.5281/zenodo.24505991), published 2026-11-24). Zenodo MD5 `478d2f29a562cff35c3a477ff36d679b`, sha256 `c782abe323389ad98e7eb168deea1e618a32f7d944ba0d977af90df0240538d6`. The layer's GeoPackage `last_change` is 2026-09-17T17:56:12.261Z.
- Conversion: [`tools/build_data.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/build_data.py), with DuckDB's GDAL reader. Values copied unchanged; the GeoPackage row id `fid` dropped (`OGIM_ID` is the key); geometry unchanged; rows in Hilbert order; PMTiles by tippecanoe.
- Metadata last regenerated: 2026-12-25T09:15:17Z. A weekly job asks Zenodo for a newer OGIM version ([`tools/sync.py`](https://github.com/portolan-mirrors/ogim/blob/main/tools/sync.py)).

## License and citation

CC BY 4.0, like the whole catalog: see the root README's
[license and citation](../README.md#license-and-citation).
