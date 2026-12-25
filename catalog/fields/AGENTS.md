# Agent guide: OGIM: oil and natural gas fields

Data: `https://data.source.coop/portolan-mirrors/ogim/fields/fields.parquet`. MultiPolygon, MultiPolygon Z in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common operators (`OPERATOR`, as the sources spell them): SONATRACH (288); NEDERLANDSE AARDOLIE MAATSCHAPPIJ B.V. (181); KHALDA PETROLEUM CO (130); ARABIAN GULF OIL CO (124); WAHA OIL CO (81); HARBOUR ENERGY PLC (66).
- Most common reservoir types (`RESERVOIR_TYPE`): OIL (2,486); GAS (1,648); OIL FIELD (1,060); OIL FIELDS (878); GAS FIELDS (560); RESERVES FIELDS (477).
- Most common states or provinces (`STATE_PROV`): COLORADO (1,222); WYOMING (1,138); KENTUCKY (806); SASKATCHEWAN (769); OHIO (712); PENNSYLVANIA (587).

## Recipe

`AREA_KM2` by `COUNTRY`, counting only rows that have a value (-999 is missing):

```sql
SELECT COUNTRY,
       count(*) AS records,
       count(*) FILTER (WHERE AREA_KM2 >= 0) AS with_value,
       round(sum(AREA_KM2) FILTER (WHERE AREA_KM2 >= 0)) AS total_km2
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/fields/fields.parquet')
GROUP BY COUNTRY
ORDER BY total_km2 DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 9,977 | 56% |
| `NAME` | 16,467 | 93% |
| `RESERVOIR_TYPE` | 8,813 | 50% |
| `OPERATOR` | 2,919 | 16% |
| `AREA_KM2` | 17,742 | 100% |

## Traps

- Many field outlines come from old sources; check `SRC_DATE` (the README's source table) before using an outline as current.

Related: [basins](../basins/AGENTS.md), [license-blocks](../license-blocks/AGENTS.md), [wells](../wells/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
