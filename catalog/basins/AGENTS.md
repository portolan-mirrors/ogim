# Agent guide: OGIM: oil and natural gas basins

Data: `https://data.source.coop/portolan-mirrors/ogim/basins/basins.parquet`. MultiPolygon in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common states or provinces (`STATE_PROV`): ALBERTA, SASKATCHEWAN (2); COAHUILA, NUEVO LEÓN, TAMAULIPAS, TEXAS (2); COLORADO, NEW MEXICO (2); ALBERTA (1); ALBERTA, BRITISH COLUMBIA (1); ALBERTA, BRITISH COLUMBIA, SASKATCHEWAN (1).

## Recipe

`AREA_KM2` by `COUNTRY`, counting only rows that have a value (-999 is missing):

```sql
SELECT COUNTRY,
       count(*) AS records,
       count(*) FILTER (WHERE AREA_KM2 >= 0) AS with_value,
       round(sum(AREA_KM2) FILTER (WHERE AREA_KM2 >= 0)) AS total_km2
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/basins/basins.parquet')
GROUP BY COUNTRY
ORDER BY total_km2 DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `REGION` | 690 | 97% |
| `STATE_PROV` | 27 | 4% |
| `NAME` | 709 | 100% |
| `RESERVOIR_TYPE` | 0 | 0% |
| `OPERATOR` | 0 | 0% |
| `AREA_KM2` | 709 | 100% |

Related: [fields](../fields/AGENTS.md), [license-blocks](../license-blocks/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
