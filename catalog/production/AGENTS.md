# Agent guide: OGIM: oil and natural gas production (United States, 2022)

Data: `https://data.source.coop/portolan-mirrors/ogim/production/production.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common drilling directions (`DRILL_TYPE`): VERTICAL (313,925); HORIZONTAL (67,138); DIRECTIONAL (10,447); DEVIATED (179); OTHER HORIZONTAL (60).
- Most common facility types (`FAC_TYPE`): GAS (147,364); OIL (100,611); OIL & GAS (66,987); OIL AND GAS (63,389); GAS PRODUCTION (53,809); NATURAL GAS (36,460).
- Most common operators (`OPERATOR`, as the sources spell them): DIVERSIFIED PRODUCTION LLC (32,635); DIVERSIFIED PROD LLC (21,467); CHEVRON U.S.A. INC. (21,189); HILCORP ENERGY COMPANY (21,054); AERA ENERGY LLC (16,958); SCOUT ENERGY MANAGEMENT LLC (15,002).
- Most common states or provinces (`STATE_PROV`): TEXAS (233,909); PENNSYLVANIA (90,738); CALIFORNIA (80,890); OHIO (63,463); WEST VIRGINIA (62,603); OKLAHOMA (52,841).

## Recipe

`GAS_MCF` by `STATE_PROV`, counting only rows that have a value (-999 is missing):

```sql
SELECT STATE_PROV,
       count(*) AS records,
       count(*) FILTER (WHERE GAS_MCF >= 0) AS with_value,
       round(sum(GAS_MCF) FILTER (WHERE GAS_MCF >= 0)) AS total_gas_mcf
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/production/production.parquet')
GROUP BY STATE_PROV
ORDER BY total_gas_mcf DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `FAC_NAME` | 567,499 | 65% |
| `FAC_TYPE` | 551,611 | 63% |
| `FAC_STATUS` | 460,019 | 53% |
| `OPERATOR` | 870,878 | >99% |
| `SPUD_DATE` | 285,950 | 33% |
| `COMP_DATE` | 109,952 | 13% |
| `DRILL_TYPE` | 391,749 | 45% |
| `OIL_BBL` | 870,921 | 100% |
| `GAS_MCF` | 870,921 | 100% |
| `WATER_BBL` | 0 | 0% |
| `CONDENSATE_BBL` | 341,475 | 39% |
| `PROD_DAYS` | 451,020 | 52% |
| `PROD_YEAR` | 870,921 | 100% |
| `ENTITY_TYPE` | 870,921 | 100% |

## Traps

- In v3.1 every row is in the United States and has `PROD_YEAR` 2022. <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT COUNTRY, PROD_YEAR FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/production/production.parquet') WHERE COUNTRY <> 'UNITED STATES OF AMERICA' OR PROD_YEAR <> 2022 LIMIT 1 -->
- A row is a reporting unit (`ENTITY_TYPE`): a well, a lease or a production reporting unit, depending on the state. Never count rows as wells; sum the volumes.
- `WATER_BBL` is -999 (missing) in every row of v3.1. <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT WATER_BBL FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/production/production.parquet') WHERE WATER_BBL <> -999 LIMIT 1 -->
- Volumes of -999 are missing; filter `> 0` (or `>= 0`) before summing, or the sum goes negative.

Related: [wells](../wells/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
