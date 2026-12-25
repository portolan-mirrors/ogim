# Agent guide: OGIM, the Oil and Gas Infrastructure Mapping database

Every claim here is quoted from a source or measured from the data with the query beside it. The
sources are EDF's [Zenodo record](https://zenodo.org/records/24505991) of OGIM v3.1, EDF's
[README of v2.7](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf) (the
newest that documents the columns) and the article
[Omara et al. (2023)](https://doi.org/10.5194/essd-15-3761-2023).

Root: `https://data.source.coop/portolan-mirrors/ogim/catalog.json`.

## Which collection

One collection per layer of EDF's GeoPackage, each one GeoParquet file (the `data` asset) and,
for the map layers, one PMTiles file. The ids:

| You want | Read |
|---|---|
| Wells (wellheads) | [wells](wells/AGENTS.md) |
| Oil and gas production volumes (United States only) | [production](production/AGENTS.md) |
| Pipelines | [pipelines](pipelines/AGENTS.md) |
| Compressor stations (the Americas only) | [compressor-stations](compressor-stations/AGENTS.md) |
| Gas flaring sites and yearly volumes | [flaring-detections](flaring-detections/AGENTS.md) |
| Processing plants, terminals, LNG, refineries | [gathering-processing](gathering-processing/AGENTS.md), [petroleum-terminals](petroleum-terminals/AGENTS.md), [lng-facilities](lng-facilities/AGENTS.md), [refineries](refineries/AGENTS.md) |
| Other facilities | [offshore-platforms](offshore-platforms/AGENTS.md), [tank-batteries](tank-batteries/AGENTS.md), [injection-disposal](injection-disposal/AGENTS.md), [equipment-components](equipment-components/AGENTS.md), [stations-other](stations-other/AGENTS.md) |
| Areas: fields, licence blocks, basins | [fields](fields/AGENTS.md), [license-blocks](license-blocks/AGENTS.md), [basins](basins/AGENTS.md) |
| Well pads found by machine learning (North Africa) | [ml-well-pads](ml-well-pads/AGENTS.md) |
| Where a record came from | [data-catalog](data-catalog/AGENTS.md) |

Every spatial collection shares the core columns `OGIM_ID`, `CATEGORY`, `REGION`, `COUNTRY`,
`STATE_PROV`, `SRC_REF_ID` and `geometry`. The v2.7 README on `OGIM_ID`: "Values do not repeat
across infrastructure categories", and in v3.1 no id repeats across the collections. EDF does
not say whether an id is kept from one version to the next, so do not join two versions on it.

<!-- claim-check: /* pinned: zenodo.24505991 */ SELECT OGIM_ID FROM read_parquet(['https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet', 'https://data.source.coop/portolan-mirrors/ogim/production/production.parquet', 'https://data.source.coop/portolan-mirrors/ogim/ml-well-pads/ml-well-pads.parquet', 'https://data.source.coop/portolan-mirrors/ogim/offshore-platforms/offshore-platforms.parquet', 'https://data.source.coop/portolan-mirrors/ogim/tank-batteries/tank-batteries.parquet', 'https://data.source.coop/portolan-mirrors/ogim/injection-disposal/injection-disposal.parquet', 'https://data.source.coop/portolan-mirrors/ogim/equipment-components/equipment-components.parquet', 'https://data.source.coop/portolan-mirrors/ogim/flaring-detections/flaring-detections.parquet', 'https://data.source.coop/portolan-mirrors/ogim/pipelines/pipelines.parquet', 'https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet', 'https://data.source.coop/portolan-mirrors/ogim/gathering-processing/gathering-processing.parquet', 'https://data.source.coop/portolan-mirrors/ogim/stations-other/stations-other.parquet', 'https://data.source.coop/portolan-mirrors/ogim/petroleum-terminals/petroleum-terminals.parquet', 'https://data.source.coop/portolan-mirrors/ogim/lng-facilities/lng-facilities.parquet', 'https://data.source.coop/portolan-mirrors/ogim/refineries/refineries.parquet', 'https://data.source.coop/portolan-mirrors/ogim/fields/fields.parquet', 'https://data.source.coop/portolan-mirrors/ogim/license-blocks/license-blocks.parquet', 'https://data.source.coop/portolan-mirrors/ogim/basins/basins.parquet'], union_by_name = true) GROUP BY 1 HAVING count(*) > 1 LIMIT 1 -->

## Wells per country

```sql
INSTALL httpfs; LOAD httpfs;
SELECT COUNTRY, count(*) AS wells
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet')
GROUP BY COUNTRY
ORDER BY wells DESC
LIMIT 15;
```

The counts show what each country's sources publish, not every well that exists: the wells
layer is built from what governments and other sources release (the data-catalog collection
lists them). The United States and Canada hold most of the rows in v3.1.

<!-- claim-check: /* pinned: zenodo.24505991 */ SELECT 1 FROM (SELECT count(*) FILTER (WHERE COUNTRY IN ('UNITED STATES OF AMERICA', 'CANADA')) AS na, count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet')) WHERE 2 * na <= n -->

Operating wells only, by `OGIM_STATUS` (EDF's binning of the source's status; `N/A` means the
source gave none):

```sql
SELECT COUNTRY, count(*) AS wells
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet')
WHERE OGIM_STATUS IN ('PRODUCING', 'OPERATIONAL')
GROUP BY COUNTRY
ORDER BY wells DESC
LIMIT 15;
```

## Pipeline kilometres in a bounding box

Pipeline length inside a box (here west Texas and south-east New Mexico, roughly the Permian
Basin: longitude -104.5 to -100.5, latitude 30.5 to 33.5). Filter on the `bbox` column first so
DuckDB reads only the row groups it needs, clip each line to the box, and measure on the
ellipsoid:

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
SET geometry_always_xy = true;
SELECT round(sum(ST_Length_Spheroid(ST_Intersection(geometry,
           ST_MakeEnvelope(-104.5, 30.5, -100.5, 33.5)))) / 1000) AS pipeline_km,
       count(*) AS segments
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/pipelines/pipelines.parquet')
WHERE bbox.xmin <= -100.5 AND bbox.xmax >= -104.5
  AND bbox.ymin <= 33.5 AND bbox.ymax >= 30.5;
```

Without `SET geometry_always_xy = true`, DuckDB 2.0 refuses `ST_Length_Spheroid` (and with it
set to false, reads the coordinates as latitude first and returns wrong lengths). `ST_Length`
returns degrees. Two sources can draw the same pipe, so a total can count one pipe twice.

## Records in a bounding box

Every GeoParquet has a `bbox` struct column. Filter on it and DuckDB reads only the row groups
that overlap (rows are in Hilbert order). Swap in any map collection id:

<!-- query: no-rows -->
```sql
SELECT OGIM_ID, COUNTRY, STATE_PROV
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet')
WHERE bbox.xmin <= -100.5 AND bbox.xmax >= -104.5
  AND bbox.ymin <= 33.5 AND bbox.ymax >= 30.5
LIMIT 10;
```

## Joining records to their sources

`SRC_REF_ID` names a record's source(s) in the [data-catalog](data-catalog/AGENTS.md)
collection, comma-separated (with or without a space) when attributes came from several
sources. It is text in most layers and an integer in flaring-detections and ml-well-pads; the
cast below handles both. Records per source in one layer:

```sql
WITH r AS (
  SELECT OGIM_ID,
         TRY_CAST(trim(unnest(string_split(CAST(SRC_REF_ID AS VARCHAR), ','))) AS INTEGER) AS id
  FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/refineries/refineries.parquet')
)
SELECT c.SRC_ID, c.SRC_NAME, c.SRC_YEAR, count(DISTINCT r.OGIM_ID) AS records
FROM r LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet') c
  ON c.SRC_ID = r.id
GROUP BY ALL
ORDER BY records DESC;
```

## Data quality scores

Most facility layers carry `ATTRIBUTE_SCORE`, `DATA_SOURCE_SCORE`, `UPDATE_FREQUENCY_SCORE` and
`AGGREGATE_QUALITY_SCORE`. They are new in v3, and EDF has not published their definitions (the
v3 article is in review). The 2023 article's section 2.3 describes the v2 scheme: a source
reliability score and an update frequency score from 1 to 5, an attribute richness score, and
a normalized aggregate. In v3.1 the aggregate equals the mean of `ATTRIBUTE_SCORE / 6`,
`(DATA_SOURCE_SCORE - 1) / 4` and `(UPDATE_FREQUENCY_SCORE - 1) / 4` in every layer that has it.
<!-- claim-check: /* pinned: zenodo.24505991 */ SELECT OGIM_ID FROM read_parquet(['https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet', 'https://data.source.coop/portolan-mirrors/ogim/offshore-platforms/offshore-platforms.parquet', 'https://data.source.coop/portolan-mirrors/ogim/tank-batteries/tank-batteries.parquet', 'https://data.source.coop/portolan-mirrors/ogim/injection-disposal/injection-disposal.parquet', 'https://data.source.coop/portolan-mirrors/ogim/equipment-components/equipment-components.parquet', 'https://data.source.coop/portolan-mirrors/ogim/pipelines/pipelines.parquet', 'https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet', 'https://data.source.coop/portolan-mirrors/ogim/gathering-processing/gathering-processing.parquet', 'https://data.source.coop/portolan-mirrors/ogim/stations-other/stations-other.parquet', 'https://data.source.coop/portolan-mirrors/ogim/petroleum-terminals/petroleum-terminals.parquet', 'https://data.source.coop/portolan-mirrors/ogim/lng-facilities/lng-facilities.parquet', 'https://data.source.coop/portolan-mirrors/ogim/refineries/refineries.parquet'], union_by_name = true) WHERE abs(AGGREGATE_QUALITY_SCORE - (ATTRIBUTE_SCORE / 6 + (DATA_SOURCE_SCORE - 1) / 4 + (UPDATE_FREQUENCY_SCORE - 1) / 4) / 3) > 1e-6 LIMIT 1 -->
Treat the scores as EDF's ranking of its sources, not
as a measured accuracy.

## Reading the files

- Coordinates are OGC:CRS84: longitude, latitude, degrees, as in EDF's GeoPackage (EPSG:4326).
- Missing values are codes, not nulls. The v2.7 README: OGIM assigns "“N/A” to string
  attributes, -999 to numerical attributes, and a generic date of “1900-01-01” to date/datetime
  attributes". Filter them before any aggregate.
- Dates are text, `YYYY-MM-DD`. A source that gives only a year becomes `YYYY-01-01`.
- `SRC_DATE` is the publication date of the record's source, not when the asset was built or
  last checked. The Zenodo record: "Some records may contain out-of-date information, for
  example, if a facility's status has changed since we last visited a data source."
- `OPERATOR` is as the source wrote it. The v2.7 README: "No modifications have been made to
  standardize operator names or associate subsidiaries with parent companies."

## Licence

CC BY 4.0. Credit EDF and MethaneSAT and cite the articles in the root
[README](README.md#license-and-citation).

## Structure

Every collection sits directly under the root, with its `collection.json`, `README.md` and
this kind of guide; the map collections add styles in `styles/` and a thumbnail. Assets resolve
relative to the object that lists them; the root and each collection carry an absolute `self`
link. When a sync replaces a data file with one from a newer OGIM version, the previous file stays
at `<collection>/versions/<sync time>/` and appears as an asset with the role `archive`.
