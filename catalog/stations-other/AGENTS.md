# Agent guide: OGIM: other stations (metering, regulating, pumping)

Data: `https://data.source.coop/portolan-mirrors/ogim/stations-other/stations-other.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common commodities (`COMMODITY`): NATURAL GAS (3,778); CRUDE (586); REFINED PRODUCT (520); CRUDE OIL (455); NGL (284); HVP PRODUCTS (135).
- Most common facility types (`FAC_TYPE`): REGULATOR STATION (2,223); PETROLEUM, OIL, AND LUBRICANTS PUMPING STATION (1,623); METER STATION (1,483); PUMP STATION (924); GAS FISCAL MEASUREMENT POINT (PIST) (570); CRUDE FISCAL MEASUREMENT POINT (LACT) (487).
- Most common statuses (`OGIM_STATUS`): OPERATIONAL (4,767); ABANDONED (86); INACTIVE (58); PERMITTING (20); UNDER CONSTRUCTION (2).
- Most common operators (`OPERATOR`, as the sources spell them): NOVA GAS TRANSMISSION LTD. (949); YPF S.A. (416); PAN AMERICAN ENERGY (SUCURSAL ARGENTINA) LLC (351); PAN AMERICAN ENERGY SL (333); PEMBINA PIPELINE CORPORATION (250); APEX UTILITIES INC. (190).
- Most common states or provinces (`STATE_PROV`): ALBERTA (4,785); CHUBUT (558); NEUQUÉN (428); TEXAS (407); SANTA CRUZ (212); BRITISH COLUMBIA (139).

## Recipe

Records by facility type and status, as the sources describe them:

```sql
SELECT FAC_TYPE, OGIM_STATUS, count(*) AS records
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/stations-other/stations-other.parquet')
GROUP BY ALL
ORDER BY records DESC
LIMIT 15;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 8,456 | >99% |
| `FAC_NAME` | 3,670 | 43% |
| `FAC_ID` | 6,854 | 81% |
| `FAC_STATUS` | 4,933 | 58% |
| `OGIM_STATUS` | 4,933 | 58% |
| `OPERATOR` | 8,394 | >99% |
| `INSTALL_DATE` | 139 | 2% |
| `COMMODITY` | 6,212 | 73% |

Related: [pipelines](../pipelines/AGENTS.md), [compressor-stations](../compressor-stations/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
