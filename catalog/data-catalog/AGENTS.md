# Agent guide: OGIM: data sources (Data_Catalog)

Data: `https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet`. Plain Parquet, one row per source; `SRC_ID` is the key the other collections' `SRC_REF_ID` points to (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## Recipe

Which sources feed the wells layer, with their update frequency:

```sql
SELECT SRC_ID, SRC_NAME, SRC_TYPE, UPDATE_FREQ, SRC_YEAR, SRC_URL
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet')
WHERE HAS_WELLS = 1
ORDER BY SRC_ID;
```

## Traps

- `SRC_ID` is unique, but not a run of numbers: ids are missing from the sequence, so never read a gap as a missing table row. The build checks every id the other collections name in `SRC_REF_ID` against this table; in v3.1 all of them are here. <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT 1 FROM (SELECT count(*) AS n, max(SRC_ID) AS m FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/data-catalog/data-catalog.parquet')) WHERE m = n -->
- `SRC_YEAR` and `SRC_MNTH` are the publication year and month of the source; `LASTVISIT` is when EDF last downloaded it.
