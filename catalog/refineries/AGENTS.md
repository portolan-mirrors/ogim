# Agent guide: OGIM: crude oil refineries

Data: `https://data.source.coop/portolan-mirrors/ogim/refineries/refineries.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common commodities (`COMMODITY`): OIL (9); CRUDE OIL (8); GAS (3); GASOLINE, KEROSENE, DIESEL, FUEL OIL, ASPHALT (1).
- Most common facility types (`FAC_TYPE`): REFINERY (10); ASPHALT REFINERY (2); LUBRICANTS AND PETROLEUM DERIVATIVES (1); SHALE INDUSTRIALIZATION UNIT (1); UPGRADER (1).
- Most common statuses (`OGIM_STATUS`): OPERATIONAL (141); OTHER (2); INACTIVE (1).
- Most common operators (`OPERATOR`, as the sources spell them): SINOPEC (26); CHINA NATIONAL PETROLEUM CORP. (25); EXXONMOBIL REFINING + SUPPLY CO. (12); PETROLEO BRASILEIRO S/A (11); PERTAMINA (8); PHILLIPS 66 COMPANY (8).
- Most common states or provinces (`STATE_PROV`): TEXAS (34); LOUISIANA (15); CALIFORNIA (14); SÃO PAULO (9); BUENOS AIRES (8); LIAONING (8).

## Recipe

`LIQ_CAPACITY_BPD` by `COUNTRY`, counting only rows that have a value (-999 is missing):

```sql
SELECT COUNTRY,
       count(*) AS records,
       count(*) FILTER (WHERE LIQ_CAPACITY_BPD >= 0) AS with_value,
       round(sum(LIQ_CAPACITY_BPD) FILTER (WHERE LIQ_CAPACITY_BPD >= 0)) AS total_liq_capacity_bpd
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/refineries/refineries.parquet')
GROUP BY COUNTRY
ORDER BY total_liq_capacity_bpd DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 640 | 92% |
| `FAC_NAME` | 685 | 99% |
| `FAC_ID` | 211 | 30% |
| `FAC_TYPE` | 15 | 2% |
| `FAC_STATUS` | 144 | 21% |
| `OGIM_STATUS` | 144 | 21% |
| `OPERATOR` | 589 | 85% |
| `INSTALL_DATE` | 12 | 2% |
| `COMMODITY` | 21 | 3% |
| `LIQ_CAPACITY_BPD` | 609 | 88% |
| `LIQ_THROUGHPUT_BPD` | 0 | 0% |
| `NUM_STORAGE_TANKS` | 0 | 0% |

Related: [petroleum-terminals](../petroleum-terminals/AGENTS.md), [pipelines](../pipelines/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
