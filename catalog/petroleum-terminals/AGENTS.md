# Agent guide: OGIM: petroleum terminals

Data: `https://data.source.coop/portolan-mirrors/ogim/petroleum-terminals/petroleum-terminals.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common commodities (`COMMODITY`): REFINED (763); REFINED, CHEMICALS (388); CRUDE (189); CRUDE OIL (172); REFINED, BIOFUEL (148); ASPHALT (141).
- Most common facility types (`FAC_TYPE`): BULK TERMINAL (866); MARINE TERMINAL (566); TANK FARM/OIL LOADING AND UNLOADING TERMINAL (353); TANK FARM (200); REFINERY TERMINAL (146); AIRPORT TERMINAL (122).
- Most common statuses (`OGIM_STATUS`): OPERATIONAL (2,851); INACTIVE (212); ABANDONED (53); OTHER (27); PERMITTING (4).
- Most common operators (`OPERATOR`, as the sources spell them): CENOVUS ENERGY INC. (67); GIBSON ENERGY INC. (63); PLAINS MIDSTREAM CANADA ULC (57); SECURE ENERGY SERVICES INC. (53); PEMBINA PIPELINE CORPORATION (49); INTER PIPELINE LTD. (45).
- Most common states or provinces (`STATE_PROV`): ALBERTA (667); TEXAS (264); CALIFORNIA (137); LOUISIANA (116); NEW YORK (90); ILLINOIS (88).

## Recipe

`LIQ_CAPACITY_BPD` by `COUNTRY`, counting only rows that have a value (-999 is missing):

```sql
SELECT COUNTRY,
       count(*) AS records,
       count(*) FILTER (WHERE LIQ_CAPACITY_BPD >= 0) AS with_value,
       round(sum(LIQ_CAPACITY_BPD) FILTER (WHERE LIQ_CAPACITY_BPD >= 0)) AS total_liq_capacity_bpd
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/petroleum-terminals/petroleum-terminals.parquet')
GROUP BY COUNTRY
ORDER BY total_liq_capacity_bpd DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 3,520 | 96% |
| `FAC_NAME` | 3,284 | 90% |
| `FAC_ID` | 3,146 | 86% |
| `FAC_TYPE` | 3,135 | 86% |
| `FAC_STATUS` | 3,147 | 86% |
| `OGIM_STATUS` | 3,147 | 86% |
| `OPERATOR` | 1,226 | 33% |
| `INSTALL_DATE` | 437 | 12% |
| `COMMODITY` | 2,450 | 67% |
| `LIQ_CAPACITY_BPD` | 2,173 | 59% |
| `LIQ_THROUGHPUT_BPD` | 0 | 0% |
| `GAS_CAPACITY_MMCFD` | 82 | 2% |
| `GAS_THROUGHPUT_MMCFD` | 3 | <1% |
| `NUM_STORAGE_TANKS` | 102 | 3% |

Related: [refineries](../refineries/AGENTS.md), [pipelines](../pipelines/AGENTS.md), [lng-facilities](../lng-facilities/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
