# Agent guide: OGIM: gathering and processing facilities

Data: `https://data.source.coop/portolan-mirrors/ogim/gathering-processing/gathering-processing.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common commodities (`COMMODITY`): GAS (86); OIL (17); OIL/GAS (2).
- Most common facility types (`FAC_TYPE`): GAS GATHERING SYSTEM (6,425); GAS PLANT SWEET (821); GATHERING STATION (278); GAS PROCESSING PLANT (247); OIL TREATMENT PLANT (247); GAS PLANT (235).
- Most common statuses (`OGIM_STATUS`): INACTIVE (4,360); OPERATIONAL (3,309); ABANDONED (597); OTHER (108); PERMITTING (8); UNDER CONSTRUCTION (1).
- Most common operators (`OPERATOR`, as the sources spell them): CANADIAN NATURAL RESOURCES LIMITED (1,321); CENOVUS ENERGY INC. (435); TOURMALINE OIL CORP. (370); YPF S.A. (311); OVINTIV CANADA ULC (226); EMBER RESOURCES INC. (214).
- Most common states or provinces (`STATE_PROV`): ALBERTA (7,944); NEUQUÉN (293); TEXAS (176); TAMAULIPAS (168); ONTARIO (160); SANTA CRUZ (147).

## Recipe

`GAS_THROUGHPUT_MMCFD` by `COUNTRY`, counting only rows that have a value (-999 is missing):

```sql
SELECT COUNTRY,
       count(*) AS records,
       count(*) FILTER (WHERE GAS_THROUGHPUT_MMCFD >= 0) AS with_value,
       round(sum(GAS_THROUGHPUT_MMCFD) FILTER (WHERE GAS_THROUGHPUT_MMCFD >= 0)) AS total_gas_throughput_mmcfd
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/gathering-processing/gathering-processing.parquet')
GROUP BY COUNTRY
ORDER BY total_gas_throughput_mmcfd DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 10,371 | >99% |
| `FAC_NAME` | 10,074 | 97% |
| `FAC_ID` | 8,463 | 81% |
| `FAC_TYPE` | 9,762 | 94% |
| `FAC_STATUS` | 8,383 | 81% |
| `OGIM_STATUS` | 8,383 | 81% |
| `OPERATOR` | 9,546 | 92% |
| `INSTALL_DATE` | 8,081 | 78% |
| `COMMODITY` | 105 | 1% |
| `LIQ_CAPACITY_BPD` | 74 | <1% |
| `LIQ_THROUGHPUT_BPD` | 0 | 0% |
| `GAS_CAPACITY_MMCFD` | 617 | 6% |
| `GAS_THROUGHPUT_MMCFD` | 3,896 | 37% |
| `NUM_COMPR_UNITS` | 0 | 0% |
| `NUM_STORAGE_TANKS` | 0 | 0% |
| `SITE_HP` | 0 | 0% |

Related: [pipelines](../pipelines/AGENTS.md), [tank-batteries](../tank-batteries/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
