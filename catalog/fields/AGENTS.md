# Agent guide: OGIM: oil and natural gas fields

Data: `https://data.source.coop/portolan-mirrors/ogim/fields/fields.parquet` (17,742 rows, `table:row_count`). Geometry: MultiPolygon, MultiPolygon Z in OGC:CRS84 (longitude, latitude, degrees). Filter on the `bbox` struct column before any geometry function. For lengths and areas in metres, load spatial and run `SET geometry_always_xy = true` first, then use `ST_Length_Spheroid` or `ST_Area_Spheroid`; `ST_Distance` and `ST_Length` on these coordinates return degrees.

Built from OGIM v3.1 ([Zenodo record 24505991](https://zenodo.org/records/24505991)).
Column descriptions are in [collection.json](collection.json) (`table:columns`) and the
[README](README.md#schema); the catalog-wide guide is [../AGENTS.md](../AGENTS.md).

## Recipes

DuckDB with `INSTALL httpfs; LOAD httpfs;` (and `spatial` for geometry functions).

Records by country:

```sql
SELECT COUNTRY, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/fields/fields.parquet')
GROUP BY COUNTRY
ORDER BY records DESC
LIMIT 10;
```

Records in a bounding box (west, south, east, north), reading only the row groups it needs:

<!-- query: no-rows -->
```sql
SELECT OGIM_ID, COUNTRY
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/fields/fields.parquet')
WHERE bbox.xmin <= -100.5 AND bbox.xmax >= -104.5
  AND bbox.ymin <= 33.5 AND bbox.ymax >= 30.5
LIMIT 10;
```

Records with their sources' names (`SRC_REF_ID` can list several ids):

```sql
WITH r AS (
  SELECT OGIM_ID,
         TRY_CAST(trim(unnest(string_split(CAST(SRC_REF_ID AS VARCHAR), ','))) AS INTEGER) AS id
  FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/fields/fields.parquet')
)
SELECT c.SRC_NAME, count(DISTINCT r.OGIM_ID) AS records
FROM r LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet') c ON c.SRC_ID = r.id
GROUP BY ALL
ORDER BY records DESC;
```

`OGIM_ID` is unique in this collection.
<!-- claim-check: SELECT OGIM_ID FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/fields/fields.parquet') GROUP BY 1 HAVING count(*) > 1 -->

## Traps that give silently wrong answers

- Missing values are codes, not nulls: `N/A` in text, -999 in numbers, `1900-01-01` in dates (EDF's v2.7 README). Filter them before any count, sum or average: `WHERE x > 0`, `WHERE d > '1900-01-01'`, `WHERE s <> 'N/A'`.
- Dates are text (`YYYY-MM-DD`); compare them as strings or `TRY_CAST` them.
- `SRC_REF_ID` is text with comma-separated ids where several sources fed a record; split it before joining (recipe above).
- Many field outlines come from old sources; check `SRC_DATE` (the README's source table) before using an outline as current.

## Licence

CC BY 4.0: credit "OGIM database, Environmental Defense Fund (EDF) and MethaneSAT, LLC" and cite the article in the root README.
