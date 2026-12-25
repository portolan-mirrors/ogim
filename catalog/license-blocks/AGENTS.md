# Agent guide: OGIM: oil and natural gas license blocks

Data: `https://data.source.coop/portolan-mirrors/ogim/license-blocks/license-blocks.parquet`. MultiPolygon, MultiPolygon Z in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common operators (`OPERATOR`, as the sources spell them): YPFB CORPORACION (89); INEOS E&P A/S (11); EQUINOR CANADA LTD. (7); EXXONMOBIL CANADA LTD. (7); TOTAL E&P DANMARK A/S (7); CENOVUS ENERGY INC. (6).
- Most common reservoir types (`RESERVOIR_TYPE`): CONDENSATE, GAS, LPG, OIL, PETROLEUM (16); CONVENTIONAL PETROLEUM (EXCLUDING COAL SEAM GAS AND GAS HYDRATES) (8); CONDENSATE, GAS, OIL (2); PETROLEUM (2); COAL SEAM GAS, CONDENSATE, GAS, LPG, OIL, PETROLEUM (1); CONDENSATE, GAS (1).
- Most common states or provinces (`STATE_PROV`): BARENTS SEA (947); NORWEGIAN SEA (596); NORTH SEA (284); NEWFOUNDLAND AND LABRADOR (27).

## Recipe

`AREA_KM2` by `COUNTRY`, counting only rows that have a value (-999 is missing):

```sql
SELECT COUNTRY,
       count(*) AS records,
       count(*) FILTER (WHERE AREA_KM2 >= 0) AS with_value,
       round(sum(AREA_KM2) FILTER (WHERE AREA_KM2 >= 0)) AS total_km2
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/license-blocks/license-blocks.parquet')
GROUP BY COUNTRY
ORDER BY total_km2 DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 1,854 | 65% |
| `NAME` | 2,830 | >99% |
| `RESERVOIR_TYPE` | 37 | 1% |
| `OPERATOR` | 175 | 6% |
| `AREA_KM2` | 2,833 | 100% |

Related: [fields](../fields/AGENTS.md), [basins](../basins/AGENTS.md), [offshore-platforms](../offshore-platforms/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
