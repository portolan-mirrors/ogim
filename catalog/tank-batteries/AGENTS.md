# Agent guide: OGIM: tank batteries

Data: `https://data.source.coop/portolan-mirrors/ogim/tank-batteries/tank-batteries.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common facility types (`FAC_TYPE`): CRUDE OIL SINGLE-WELL BATTERY (44,044); GAS SINGLE-WELL BATTERY (20,746); GAS MULTIWELL GROUP BATTERY (7,395); CRUDE BITUMEN SINGLE-WELL BATTERY (6,577); CRUDE OIL MULTIWELL PRORATION BATTERY (4,339); GAS TEST BATTERY (3,349).
- Most common statuses (`OGIM_STATUS`): INACTIVE (78,955); OPERATIONAL (27,041); ABANDONED (3,719); OTHER (1,456); PERMITTING (234); UNDER CONSTRUCTION (17).
- Most common operators (`OPERATOR`, as the sources spell them): CANADIAN NATURAL RESOURCES LIMITED (16,909); CENOVUS ENERGY INC. (8,796); TOURMALINE OIL CORP. (2,945); TORXEN ENERGY LTD. (2,720); OBSIDIAN ENERGY LTD. (2,593); WHITECAP RESOURCES INC. (2,591).
- Most common states or provinces (`STATE_PROV`): ALBERTA (99,360); SHANDONG (4,625); SANTA CRUZ (3,075); SASKATCHEWAN (3,044); COLORADO (2,562); MICHIGAN (2,280).

## Recipe

Records by facility type and status, as the sources describe them:

```sql
SELECT FAC_TYPE, OGIM_STATUS, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/tank-batteries/tank-batteries.parquet')
GROUP BY ALL
ORDER BY records DESC
LIMIT 15;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 131,000 | >99% |
| `FAC_NAME` | 116,709 | 88% |
| `FAC_ID` | 112,279 | 85% |
| `FAC_TYPE` | 111,516 | 84% |
| `FAC_STATUS` | 111,422 | 84% |
| `OGIM_STATUS` | 111,422 | 84% |
| `OPERATOR` | 117,467 | 89% |
| `INSTALL_DATE` | 115,366 | 87% |
| `COMMODITY` | 0 | 0% |
| `LIQ_CAPACITY_BPD` | 1,347 | 1% |
| `LIQ_THROUGHPUT_BPD` | 0 | 0% |
| `GAS_CAPACITY_MMCFD` | 2,996 | 2% |
| `GAS_THROUGHPUT_MMCFD` | 375 | <1% |
| `NUM_STORAGE_TANKS` | 261 | <1% |

## Traps

- EDF's v2.7 README: "lack of tanks in O&G producing regions most likely implies a gap in reporting rather than the absence of infrastructure."

Related: [wells](../wells/AGENTS.md), [gathering-processing](../gathering-processing/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
