# Agent guide: OGIM: oil and natural gas wells

Data: `https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet`. Point in OGC:CRS84. `OGIM_ID` is the key (the build checks that it is unique). The [catalog guide](../AGENTS.md) has the shared recipes and the missing-value codes.

## What the layer holds

- Most common drilling directions (`DRILL_TYPE`): VERTICAL (2,022,154); HORIZONTAL (332,840); DIRECTIONAL (98,198); CONVENTIONAL (57,743); SLANT (11,660); DEVIATED (9,729).
- Most common facility types (`FAC_TYPE`): OIL WELL (408,218); DRY HOLE (406,844); OIL (337,162); PLUGGED OIL WELL (247,890); OIL AND GAS (244,546); GAS (216,562).
- Most common statuses (`OGIM_STATUS`): ABANDONED (2,213,676); PRODUCING (1,063,441); INACTIVE (239,178); OTHER (182,098); PROPOSED (85,479); INJECTING (80,306).
- Most common operators (`OPERATOR`, as the sources spell them): CANADIAN NATURAL RESOURCES LIMITED(0HE9) (89,936); CHEVRON U.S.A. INC. (58,980); AERA ENERGY LLC (55,972); YPF S.A. (37,805); DIVERSIFIED PRODUCTION LLC (35,989); CENOVUS ENERGY INC.(A5D4) (32,808).
- Most common states or provinces (`STATE_PROV`): TEXAS (970,144); ALBERTA (478,663); OKLAHOMA (403,968); KANSAS (403,635); OHIO (236,057); CALIFORNIA (230,673).

## Recipe

Wells spudded per year in Alberta, skipping the missing date:

```sql
SELECT substr(SPUD_DATE, 1, 4) AS spud_year, count(*) AS wells
FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet')
WHERE STATE_PROV = 'ALBERTA' AND SPUD_DATE > '1900-01-01'
GROUP BY spud_year
ORDER BY spud_year DESC
LIMIT 10;
```

## What is filled in

Rows with a real value (not null and not `N/A`, -999 or a 1900 date), counted at build time. Columns not listed are filled in every row.

| Column | Rows with a value | Share |
|---|---|---|
| `STATE_PROV` | 4,508,633 | >99% |
| `FAC_NAME` | 4,437,362 | 98% |
| `FAC_ID` | 4,440,486 | 98% |
| `FAC_TYPE` | 3,646,975 | 80% |
| `DRILL_TYPE` | 2,536,613 | 56% |
| `SPUD_DATE` | 1,943,688 | 43% |
| `COMP_DATE` | 2,184,505 | 48% |
| `FAC_STATUS` | 3,956,464 | 87% |
| `OGIM_STATUS` | 3,951,098 | 87% |
| `OPERATOR` | 3,877,390 | 85% |

## Traps

- A row is a wellhead, not a well bore and not a well pad. Counts by country show what each country's sources publish: the wells of the United States and Canada are most of the layer.
- `OGIM_STATUS` is EDF's binning of the source's `FAC_STATUS`; `N/A` means the source gave no status, not that the well is inactive.
- `SPUD_DATE` and `COMP_DATE` hold 1900-01-01 when missing, and both hold some 1899 dates (`COMP_DATE` 1899-12-30, a spreadsheet zero date). Filter both before taking a year: <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT 1 FROM (SELECT count(*) FILTER (WHERE SPUD_DATE LIKE '1899%') AS s, count(*) FILTER (WHERE COMP_DATE LIKE '1899%') AS c FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet')) WHERE s = 0 OR c = 0 --> `WHERE SPUD_DATE > '1900-01-01'`.
- Coverage of the dates varies by state: in v3.1 no Texas well has a `SPUD_DATE`, while most have a `COMP_DATE`. Check a state's fill rate before reading a trend. <!-- claim-check: /* pinned: zenodo.24505991 */ SELECT 1 FROM (SELECT count(*) FILTER (WHERE SPUD_DATE > '1900-01-01') AS s, count(*) FILTER (WHERE COMP_DATE > '1900-01-01') AS c, count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/ogim/wells/wells.parquet') WHERE STATE_PROV = 'TEXAS') WHERE s > 0 OR 2 * c <= n -->

Related: [production](../production/AGENTS.md), [ml-well-pads](../ml-well-pads/AGENTS.md), [tank-batteries](../tank-batteries/AGENTS.md), [fields](../fields/AGENTS.md). They share no key with this one; match by location, `COUNTRY` or source.
