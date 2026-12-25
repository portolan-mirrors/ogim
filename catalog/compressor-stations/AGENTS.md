# Agent guide: OGIM: natural gas compressor stations

Data: `https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet` (12,156 rows, `table:row_count`). Geometry: Point in OGC:CRS84 (longitude, latitude, degrees). Filter on the `bbox` struct column before any geometry function. For lengths and areas in metres, load spatial and run `SET geometry_always_xy = true` first, then use `ST_Length_Spheroid` or `ST_Area_Spheroid`; `ST_Distance` and `ST_Length` on these coordinates return degrees.

Built from OGIM v3.1 ([Zenodo record 24505991](https://zenodo.org/records/24505991)).
Column descriptions are in [collection.json](collection.json) (`table:columns`) and the
[README](README.md#schema); the catalog-wide guide is [../AGENTS.md](../AGENTS.md).

## Recipes

DuckDB with `INSTALL httpfs; LOAD httpfs;` (and `spatial` for geometry functions).

Records by country:

```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 10;
```

Records in a bounding box (west, south, east, north), reading only the row groups it needs:

<!-- query: no-rows -->
```sql
SELECT OGIM_ID, COUNTRY, OGIM_STATUS
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet')
WHERE bbox.xmin <= -100.5 AND bbox.xmax >= -104.5
  AND bbox.ymin <= 33.5 AND bbox.ymax >= 30.5
LIMIT 10;
```

Records with their sources' names (`SRC_REF_ID` can list several ids):

```sql
WITH r AS (
  SELECT OGIM_ID,
         TRY_CAST(trim(unnest(string_split(CAST(SRC_REF_ID AS VARCHAR), ','))) AS INTEGER) AS id
  FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet')
)
SELECT c.SRC_NAME, count(DISTINCT r.OGIM_ID) AS records
FROM r LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet') c ON c.SRC_ID = r.id
GROUP BY ALL
ORDER BY records DESC;
```

`OGIM_ID` is unique in this collection.
<!-- claim-check: SELECT OGIM_ID FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet') GROUP BY 1 HAVING count(*) > 1 -->

## Traps that give silently wrong answers

- Missing values are codes, not nulls: `N/A` in text, -999 in numbers, `1900-01-01` in dates (EDF's v2.7 README). Filter them before any count, sum or average: `WHERE x > 0`, `WHERE d > '1900-01-01'`, `WHERE s <> 'N/A'`.
- Dates are text (`YYYY-MM-DD`); compare them as strings or `TRY_CAST` them.
- `SRC_REF_ID` is text with comma-separated ids where several sources fed a record; split it before joining (recipe above).
- In v3.1 every station is in the Americas; the 2023 article says the public OGIM "does not include compressor station locations for the Russian Federation". Do not read an empty country as having no compressor stations. <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT COUNTRY FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet') WHERE COUNTRY NOT IN ('CANADA', 'UNITED STATES OF AMERICA', 'ARGENTINA', 'MEXICO', 'BOLIVIA', 'BRAZIL', 'COLOMBIA', 'PERU', 'CHILE', 'VENEZUELA', 'ECUADOR', 'TRINIDAD AND TOBAGO') LIMIT 1 -->
- `SITE_HP` (horsepower) is -999 (missing) for most stations in v3.1. <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT 1 FROM (SELECT count(*) FILTER (WHERE SITE_HP = -999) AS m, count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet')) WHERE 2 * m <= n -->
- Quality scores are new in v3 and EDF has not defined them yet. In this release `AGGREGATE_QUALITY_SCORE` equals the mean of `ATTRIBUTE_SCORE / 6`, `(DATA_SOURCE_SCORE - 1) / 4` and `(UPDATE_FREQUENCY_SCORE - 1) / 4`: an equal weight on attribute richness, source reliability and update frequency, as the 2023 article's section 2.3 describes for v2. <!-- claim-check: SELECT OGIM_ID FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet') WHERE abs(AGGREGATE_QUALITY_SCORE - (ATTRIBUTE_SCORE / 6 + (DATA_SOURCE_SCORE - 1) / 4 + (UPDATE_FREQUENCY_SCORE - 1) / 4) / 3) > 1e-6 LIMIT 1 -->

## Licence

CC BY 4.0: credit "OGIM database, Environmental Defense Fund (EDF) and MethaneSAT, LLC" and cite the article in the root README.
