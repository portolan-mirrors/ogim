# Agent guide: OGIM: data sources (Data_Catalog)

Data: `https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet` (208 rows, `table:row_count`). This table has no geometry: plain Parquet, one row per source.

Built from OGIM v3.1 ([Zenodo record 24505991](https://zenodo.org/records/24505991)).
Column descriptions are in [collection.json](collection.json) (`table:columns`) and the
[README](README.md#schema); the catalog-wide guide is [../AGENTS.md](../AGENTS.md).

## Recipes

DuckDB with `INSTALL httpfs; LOAD httpfs;` (and `spatial` for geometry functions).

Which sources feed the wells layer, with their update frequency:

```sql
SELECT SRC_ID, SRC_NAME, SRC_TYPE, UPDATE_FREQ, SRC_YEAR, SRC_URL
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet')
WHERE HAS_WELLS = 1
ORDER BY SRC_ID;
```

Records per source in another collection (here the refineries), splitting the comma-separated
`SRC_REF_ID`:

```sql
WITH ids AS (
  SELECT TRY_CAST(trim(unnest(string_split(CAST(SRC_REF_ID AS VARCHAR), ','))) AS INTEGER) AS id
  FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/refineries/refineries.parquet')
)
SELECT ids.id, c.SRC_NAME, count(*) AS records
FROM ids LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet') c ON c.SRC_ID = ids.id
GROUP BY ALL
ORDER BY records DESC;
```

<!-- claim-check: SELECT SRC_ID FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet') GROUP BY 1 HAVING count(*) > 1 -->

## Traps that give silently wrong answers

- `SRC_ID` is unique, but not a run of numbers: ids are missing from the sequence, so never read a gap as a missing table row. The build checks every id the other collections name in `SRC_REF_ID` against this table; in v3.1 all of them are here. <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT 1 FROM (SELECT count(*) AS n, max(SRC_ID) AS m FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet')) WHERE m = n -->
- `SRC_YEAR` and `SRC_MNTH` are the publication year and month of the source; `LASTVISIT` is when EDF last downloaded it.

## Licence

CC BY 4.0: credit "OGIM database, Environmental Defense Fund (EDF) and MethaneSAT, LLC" and cite the article in the root README.
