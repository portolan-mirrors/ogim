# Agent guide: OGIM: offshore platforms

Data: `https://data.source.coop/portolan-mirrors/ogim/offshore-platforms/offshore-platforms.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common commodities (`COMMODITY`): OIL, GAS (431); OIL, GAS, CONDENSATE (265); GAS (178); GAS, CONDENSATE (100); OIL (73); CONDENSATE (3).
- Most common facility types (`FAC_TYPE`): FIXED LEG PLATFORM (1,079); WELLHEAD PLATFORM (758); CAISSON (280); CENTRAL PROCESSING FACILITY (215); PRODUCTION PLATFORM (178); OFFSHORE PLATFORMS (150).
- Most common statuses (`OGIM_STATUS`): OPERATIONAL (1,312); INACTIVE (524); PERMITTING (43); ABANDONED (14); UNDER CONSTRUCTION (1).
- Most common operators (`OPERATOR`, as the sources spell them): ARRAY PETROLEUM, LLC (160); ARENA OFFSHORE, LP (125); ENI (119); APACHE CORPORATION (118); W & T OFFSHORE, INC. (114); MPN (108).
- Most common states or provinces (`STATE_PROV`): GULF OF MEXICO (1,419); DELTA (21); EDO (11); BAYELSA (9); RIVERS (3); BAKI (2).

## Recipe

Records by facility type and status, as the sources describe them:

```sql
SELECT FAC_TYPE, OGIM_STATUS, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/offshore-platforms/offshore-platforms.parquet')
GROUP BY ALL
ORDER BY records DESC
LIMIT 15;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 1,467 | 38% |
| `FAC_NAME` | 3,274 | 84% |
| `FAC_ID` | 1,631 | 42% |
| `FAC_TYPE` | 3,480 | 89% |
| `FAC_STATUS` | 1,894 | 49% |
| `OGIM_STATUS` | 1,894 | 49% |
| `OPERATOR` | 2,227 | 57% |
| `INSTALL_DATE` | 1,669 | 43% |
| `COMMODITY` | 1,050 | 27% |

Related: [fields](../fields/AGENTS.md), [license-blocks](../license-blocks/AGENTS.md), [pipelines](../pipelines/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
