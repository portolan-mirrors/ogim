# Agent guide: OGIM: natural gas compressor stations

Data: `https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common commodities (`COMMODITY`): NATURAL GAS (309); GAS (17); SOUR NATURAL GAS (5); FUEL GAS (3); CO2 DENSE PHASE (2); HVP PRODUCTS (2).
- Most common facility types (`FAC_TYPE`): COMPRESSOR STATION (7,031); GATHERING COMPRESSOR STATION (2,220); BOOSTER PUMPING STATION, NATURAL GAS TRANSPORTATION (1,840); GAS COMPRESSION FACILITY (448); TRANSMISSION COMPRESSOR STATION (179); GAS COMPRESSION PLANT (89).
- Most common statuses (`OGIM_STATUS`): OPERATIONAL (5,311); INACTIVE (1,918); ABANDONED (1,824); OTHER (182); PERMITTING (62); UNDER CONSTRUCTION (6).
- Most common operators (`OPERATOR`, as the sources spell them): CANADIAN NATURAL RESOURCES LIMITED (1,738); CENOVUS ENERGY INC. (711); DCP MIDSTREAM LP (284); EMBER RESOURCES INC. (234); TORXEN ENERGY LTD. (230); PARAMOUNT RESOURCES LTD. (197).
- Most common states or provinces (`STATE_PROV`): ALBERTA (6,584); OKLAHOMA (1,275); TEXAS (561); SASKATCHEWAN (448); BRITISH COLUMBIA (447); LOUISIANA (429).

## Recipe

`SITE_HP` by `COUNTRY`, counting only rows that have a value (-999 is missing):

```sql
SELECT COUNTRY,
       count(*) AS records,
       count(*) FILTER (WHERE SITE_HP >= 0) AS with_value,
       round(sum(SITE_HP) FILTER (WHERE SITE_HP >= 0)) AS total_site_hp
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet')
GROUP BY COUNTRY
ORDER BY total_site_hp DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 12,149 | >99% |
| `FAC_NAME` | 11,757 | 97% |
| `FAC_ID` | 11,752 | 97% |
| `FAC_TYPE` | 12,022 | 99% |
| `FAC_STATUS` | 9,303 | 77% |
| `OGIM_STATUS` | 9,303 | 77% |
| `OPERATOR` | 11,968 | 98% |
| `INSTALL_DATE` | 6,701 | 55% |
| `COMMODITY` | 344 | 3% |
| `LIQ_CAPACITY_BPD` | 165 | 1% |
| `LIQ_THROUGHPUT_BPD` | 0 | 0% |
| `GAS_CAPACITY_MMCFD` | 465 | 4% |
| `GAS_THROUGHPUT_MMCFD` | 69 | <1% |
| `NUM_COMPR_UNITS` | 1,770 | 15% |
| `NUM_STORAGE_TANKS` | 0 | 0% |
| `SITE_HP` | 3,582 | 29% |

## Traps

- In v3.1 every station is in the Americas; the 2023 article says the public OGIM "does not include compressor station locations for the Russian Federation". Do not read an empty country as having no compressor stations. <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT COUNTRY FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet') WHERE COUNTRY NOT IN ('CANADA', 'UNITED STATES OF AMERICA', 'ARGENTINA', 'MEXICO', 'BOLIVIA', 'BRAZIL', 'COLOMBIA', 'PERU', 'CHILE', 'VENEZUELA', 'ECUADOR', 'TRINIDAD AND TOBAGO') LIMIT 1 -->
- `SITE_HP` (horsepower) is -999 (missing) for most stations in v3.1. <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT 1 FROM (SELECT count(*) FILTER (WHERE SITE_HP = -999) AS m, count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/compressor-stations/compressor-stations.parquet')) WHERE 2 * m <= n -->

Related: [pipelines](../pipelines/AGENTS.md), [stations-other](../stations-other/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
