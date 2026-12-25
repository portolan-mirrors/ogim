# Agent guide: OGIM: oil and natural gas pipelines

Data: `https://data.source.coop/portolan-mirrors/ogim/pipelines/pipelines.parquet`. MultiLineString, MultiLineString Z in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common commodities (`COMMODITY`): NATURAL GAS, GATHERING (334,568); NATURAL GAS (246,353); OIL-WELL EFFLUENT (76,748); NATURAL GAS, TRANSMISSION (57,038); OIL WELL EFFLUENT (46,694); CRUDE OIL, GATHERING (40,900).
- Most common facility types (`FAC_TYPE`): NATURAL GAS DISTRIBUTION (769,919); GAS GATHERING (350,732); FLOWLINE (92,462); OIL GATHERING PIPELINE (71,405); GAS TRANSMISSION (58,421); CRUDE OIL GATHERING (42,962).
- Most common statuses (`OGIM_STATUS`): OPERATIONAL (1,315,851); ABANDONED (305,303); INACTIVE (64,427); PERMITTING (2,213); OTHER (1,785); UNDER CONSTRUCTION (388).
- Most common operators (`OPERATOR`, as the sources spell them): ATCO (222,650); APEX UTILITIES INC. (219,520); CANADIAN NATURAL RESOURCES LIMITED (77,261); ENERGY TRANSFER COMPANY (53,209); PAN AMERICAN ENERGY SL (41,898); YPF S.A. (34,957).
- Most common pipe materials (`PIPE_MATERIAL`): POLYETHYLENE (563,291); STEEL (345,528); API 5L GR B (32,811); FIBREGLASS (13,029); COMPOSITE (12,220); CARBON STEEL (12,023).
- Most common states or provinces (`STATE_PROV`): ALBERTA (1,092,286); TEXAS (490,458); SASKATCHEWAN (96,736); BRITISH COLUMBIA (5,935); OKLAHOMA (3,298); LOUISIANA (2,746).

## Recipe

`PIPE_LENGTH_KM` by `COUNTRY`, counting only rows that have a value (-999 is missing):

```sql
SELECT COUNTRY,
       count(*) AS records,
       count(*) FILTER (WHERE PIPE_LENGTH_KM >= 0) AS with_value,
       round(sum(PIPE_LENGTH_KM) FILTER (WHERE PIPE_LENGTH_KM >= 0)) AS total_km
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/pipelines/pipelines.parquet')
GROUP BY COUNTRY
ORDER BY total_km DESC NULLS LAST
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 1,713,820 | 92% |
| `FAC_NAME` | 661,566 | 36% |
| `FAC_ID` | 954,157 | 51% |
| `FAC_TYPE` | 1,493,385 | 80% |
| `FAC_STATUS` | 1,689,967 | 91% |
| `OGIM_STATUS` | 1,689,967 | 91% |
| `OPERATOR` | 1,835,009 | 99% |
| `INSTALL_DATE` | 296,796 | 16% |
| `COMMODITY` | 954,084 | 51% |
| `LIQ_CAPACITY_BPD` | 81 | <1% |
| `LIQ_THROUGHPUT_BPD` | 81 | <1% |
| `GAS_CAPACITY_MMCFD` | 31 | <1% |
| `GAS_THROUGHPUT_MMCFD` | 0 | 0% |
| `PIPE_DIAMETER_MM` | 933,190 | 50% |
| `PIPE_LENGTH_KM` | 1,858,109 | 100% |
| `PIPE_MATERIAL` | 1,027,178 | 55% |

## Traps

- Lengths: the v2.7 README says `PIPE_LENGTH_KM` "is calculated for each feature in GIS by the OGIM authors, even if the original data source reports a length". To measure a clipped piece yourself, use `ST_Length_Spheroid` after `SET geometry_always_xy = true` (DuckDB 2.0 refuses the call without that setting, and assumes latitude first if it is false).
- `PIPE_DIAMETER_MM` is -999 (missing) for about half the segments in v3.1; any statistic on diameter covers only the segments that have one. <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT 1 FROM (SELECT count(*) FILTER (WHERE PIPE_DIAMETER_MM = -999) AS m, count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/pipelines/pipelines.parquet')) WHERE m < 0.4 * n OR m > 0.6 * n -->
- Segments are as the sources drew them: one pipeline can be many rows, and two sources can draw the same pipe.

Related: [compressor-stations](../compressor-stations/AGENTS.md), [stations-other](../stations-other/AGENTS.md), [petroleum-terminals](../petroleum-terminals/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
