# Agent guide: OGIM: natural gas flaring detections (VIIRS)

Data: `https://data.source.coop/portolan-mirrors/ogim/flaring-detections/flaring-detections.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common facility types (`FAC_TYPE`): OIL (18,934); GAS (5,793); LNG (146).
- Most common operators (`OPERATOR`, as the sources spell them): PetroChina (1,158); CONOCOPHILLIPS (819); EOG (639); DEVON (622); CHORD ENERGY (548); EXXON (519).

## Recipe

`MMCF_2025` by `COUNTRY`, counting only rows that have a value (-999 is missing):

```sql
SELECT COUNTRY,
       count(*) AS records,
       count(*) FILTER (WHERE MMCF_2025 >= 0) AS with_value,
       round(sum(MMCF_2025) FILTER (WHERE MMCF_2025 >= 0)) AS total_mmcf_2025
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/flaring-detections/flaring-detections.parquet')
GROUP BY COUNTRY
ORDER BY total_mmcf_2025 DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 0 | 0% |
| `FAC_NAME` | 24,726 | 90% |
| `FAC_TYPE` | 24,873 | 91% |
| `FAC_STATUS` | 0 | 0% |
| `OGIM_STATUS` | 0 | 0% |
| `OPERATOR` | 24,873 | 91% |
| `MMCF_2012` | 27,364 | 100% |
| `MMCF_2013` | 27,364 | 100% |
| `MMCF_2014` | 27,364 | 100% |
| `MMCF_2015` | 27,364 | 100% |
| `MMCF_2016` | 27,364 | 100% |
| `MMCF_2017` | 27,364 | 100% |
| `MMCF_2018` | 27,364 | 100% |
| `MMCF_2019` | 27,364 | 100% |
| `MMCF_2020` | 27,364 | 100% |
| `MMCF_2021` | 27,364 | 100% |
| `MMCF_2022` | 27,364 | 100% |
| `MMCF_2023` | 27,364 | 100% |
| `MMCF_2024` | 27,364 | 100% |
| `MMCF_2025` | 27,364 | 100% |

## Traps

- One column per year, `MMCF_2012` to `MMCF_2025`: gas flared in million cubic feet. A 0 means no volume is recorded for the site that year (EDF does not say whether that means no flaring or no estimate). Sum a year's column; never add the years' columns of one site to get a rate.
- `OGIM_STATUS` is `N/A` in every row: a detection says flaring happened, not what state the facility is in. <!-- claim-check: SELECT OGIM_STATUS FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/flaring-detections/flaring-detections.parquet') WHERE OGIM_STATUS <> 'N/A' LIMIT 1 -->
- `SRC_REF_ID` is an integer here (one source per record): join it to `SRC_ID` without splitting.

Related: [fields](../fields/AGENTS.md), [basins](../basins/AGENTS.md), [gathering-processing](../gathering-processing/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
