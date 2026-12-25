# Agent guide: OGIM: machine-learning-derived well pads (North Africa)

Data: `https://data.source.coop/portolan-mirrors/ogim/ml-well-pads/ml-well-pads.parquet`. Polygon in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## Recipe

Pad area on the ellipsoid, by country and score class:

```sql
INSTALL spatial; LOAD spatial; SET geometry_always_xy = true;
SELECT COUNTRY, BBOX_SCORE_GOOGLE >= 0.9 AS high_score, count(*) AS pads,
       round(median(ST_Area_Spheroid(geometry))) AS median_m2
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/ml-well-pads/ml-well-pads.parquet')
GROUP BY ALL
ORDER BY COUNTRY, high_score;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 0 | 0% |
| `BBOX_SCORE_GOOGLE` | 8,992 | 100% |
| `VERIFIED_ML_GOOGLE` | 8,992 | 100% |

## Traps

- EDF named the layer `ML_Oil_and_Natural_Gas_Well_Pads`, and every pad cites `SRC_REF_ID` 300, which the data-catalog collection names "THE AUTHORS (ENVIRONMENTAL DEFENSE FUND)": the pads are EDF's own product, not an operator's or a regulator's. EDF has not documented the model, its input or its accuracy. <!-- claim-check: SELECT SRC_REF_ID FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/ml-well-pads/ml-well-pads.parquet') WHERE SRC_REF_ID <> 300 LIMIT 1 -->
- There is no `SRC_DATE` in this layer. `BBOX_SCORE_GOOGLE` and `VERIFIED_ML_GOOGLE` are undocumented; read the score as a ranking within this layer.
- `SRC_REF_ID` is an integer here (one source per record): join it to `SRC_ID` without splitting.

Related: [wells](../wells/AGENTS.md), [fields](../fields/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
