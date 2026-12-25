# Agent guide: OGIM: LNG facilities

Data: `https://data.source.coop/portolan-mirrors/ogim/lng-facilities/lng-facilities.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common facility types (`FAC_TYPE`): IMPORT (309); EXPORT (238).
- Most common statuses (`OGIM_STATUS`): OPERATIONAL (380); UNDER CONSTRUCTION (112); INACTIVE (31); ABANDONED (24).
- Most common operators (`OPERATOR`, as the sources spell them): SONATRACH [100.00%] (21); VENTURE GLOBAL CALCASIEU PASS [100.00%] (18); SOUTHERN LNG COMPANY LLC [100.00%] (11); NEW FORTRESS ENERGY [100.00%] (9); GOVERNMENT OF INDONESIA [100.00%] (8); CORPUS CHRISTI LIQUEFACTION STAGE III, LLC [100.00%] (7).
- Most common states or provinces (`STATE_PROV`): LOUISIANA (32); TEXAS (24); AL KHAWR (20); JIANGSU (15); WESTERN AUSTRALIA (15); GUANGDONG (14).

## Recipe

`GAS_CAPACITY_MMCFD` by `COUNTRY`, counting only rows that have a value (-999 is missing):

```sql
SELECT COUNTRY,
       count(*) AS records,
       count(*) FILTER (WHERE GAS_CAPACITY_MMCFD >= 0) AS with_value,
       round(sum(GAS_CAPACITY_MMCFD) FILTER (WHERE GAS_CAPACITY_MMCFD >= 0)) AS total_gas_capacity_mmcfd
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/lng-facilities/lng-facilities.parquet')
GROUP BY COUNTRY
ORDER BY total_gas_capacity_mmcfd DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 512 | 94% |
| `INSTALL_DATE` | 492 | 90% |
| `COMMODITY` | 0 | 0% |
| `LIQ_CAPACITY_BPD` | 0 | 0% |
| `LIQ_THROUGHPUT_BPD` | 0 | 0% |
| `GAS_CAPACITY_MMCFD` | 542 | >99% |
| `GAS_THROUGHPUT_MMCFD` | 0 | 0% |
| `NUM_STORAGE_TANKS` | 0 | 0% |

Related: [petroleum-terminals](../petroleum-terminals/AGENTS.md), [pipelines](../pipelines/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
