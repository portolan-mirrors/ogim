# Agent guide: OGIM: equipment and components

Data: `https://data.source.coop/portolan-mirrors/ogim/equipment-components/equipment-components.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common commodities (`COMMODITY`): SOUR NATURAL GAS (107); NATURAL GAS (9); OIL-WELL EFFLUENT (7).
- Most common facility types (`FAC_TYPE`): VALVE (73,294); CRUDE OIL COLLECTOR (7,486); RISER (7,081); PETROLEUM TANK (2,348); PURGE VALVE (1,403); SCRAPPER (1,334).
- Most common statuses (`OGIM_STATUS`): OPERATIONAL (510); ABANDONED (190); INACTIVE (111); PERMITTING (13); OTHER (1); UNDER CONSTRUCTION (1).
- Most common operators (`OPERATOR`, as the sources spell them): SINOPEC ARGENTINA EXPLORATION AND PRODUCTION, INC. (30,360); CGC ENERGIA SAU (30,355); YPF S.A. (11,489); FORTISBC ENERGY INC. (3,284); TOURMALINE OIL CORP. (2,075); ARC RESOURCES LTD. (1,739).
- Most common states or provinces (`STATE_PROV`): SANTA CRUZ (61,638); BRITISH COLUMBIA (16,874); MENDOZA (6,796); CHUBUT (3,927); NEUQUÉN (3,176); ONTARIO (2,348).

## Recipe

Records by facility type and status, as the sources describe them:

```sql
SELECT FAC_TYPE, OGIM_STATUS, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/equipment-components/equipment-components.parquet')
GROUP BY ALL
ORDER BY records DESC
LIMIT 15;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 97,967 | >99% |
| `FAC_NAME` | 76,146 | 78% |
| `FAC_ID` | 17,411 | 18% |
| `FAC_TYPE` | 97,994 | >99% |
| `FAC_STATUS` | 826 | <1% |
| `OGIM_STATUS` | 826 | <1% |
| `OPERATOR` | 94,509 | 96% |
| `INSTALL_DATE` | 16,874 | 17% |
| `COMMODITY` | 123 | <1% |

Related: [gathering-processing](../gathering-processing/AGENTS.md), [compressor-stations](../compressor-stations/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
