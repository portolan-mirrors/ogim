# Agent guide: OGIM: injection and disposal facilities

Data: `https://data.source.coop/portolan-mirrors/ogim/injection-disposal/injection-disposal.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common facility types (`FAC_TYPE`): SATELLITE WATER INJECTOR (3,139); WATER INJECTION/DISPOSAL FACILITY (2,641); INJECTION/PRODUCTION SATELLITE (2,291); ENHANCED RECOVERY SCHEME (2,114); DISPOSAL (1,730); FRESH WATER INJECTION PLANT (344).
- Most common statuses (`OGIM_STATUS`): OPERATIONAL (6,790); INACTIVE (2,607); ABANDONED (391); PERMITTING (204); OTHER (138); UNDER CONSTRUCTION (1).
- Most common operators (`OPERATOR`, as the sources spell them): YPF S.A. (2,477); CANADIAN NATURAL RESOURCES LIMITED (944); WHITECAP RESOURCES INC. (797); SATURN OIL & GAS INC. (676); VEREN INC. (646); CENOVUS ENERGY INC. (580).
- Most common states or provinces (`STATE_PROV`): SASKATCHEWAN (5,109); ALBERTA (4,303); SANTA CRUZ (1,179); CHUBUT (1,156); NEUQUÉN (877); MENDOZA (508).

## Recipe

Records by facility type and status, as the sources describe them:

```sql
SELECT FAC_TYPE, OGIM_STATUS, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/injection-disposal/injection-disposal.parquet')
GROUP BY ALL
ORDER BY records DESC
LIMIT 15;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `FAC_NAME` | 13,370 | 94% |
| `FAC_ID` | 10,131 | 71% |
| `FAC_TYPE` | 14,200 | >99% |
| `FAC_STATUS` | 10,131 | 71% |
| `OGIM_STATUS` | 10,131 | 71% |
| `OPERATOR` | 14,162 | >99% |
| `INSTALL_DATE` | 4,471 | 31% |
| `COMMODITY` | 0 | 0% |
| `LIQ_CAPACITY_BPD` | 2,174 | 15% |
| `LIQ_THROUGHPUT_BPD` | 0 | 0% |
| `GAS_CAPACITY_MMCFD` | 4,763 | 34% |
| `GAS_THROUGHPUT_MMCFD` | 432 | 3% |
| `NUM_STORAGE_TANKS` | 0 | 0% |

Related: [wells](../wells/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
