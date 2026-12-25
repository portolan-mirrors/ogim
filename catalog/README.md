# OGIM: Oil and Gas Infrastructure Mapping database (EDF and MethaneSAT)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/catalog.json) · [Source repository](https://github.com/portolan-mirrors/ogim) · [Report a problem](https://github.com/portolan-mirrors/ogim/issues) · [Hosting repository](https://source.coop/portolan-mirrors/ogim)

Mirror of the [Oil and Gas Infrastructure Mapping (OGIM) database](https://zenodo.org/records/24505991) v3.1 by the Environmental Defense Fund and MethaneSAT: wells, pipelines, compressor stations, processing plants, refineries, LNG terminals and other oil and gas infrastructure compiled from public sources. One collection per GeoPackage layer, as GeoParquet with PMTiles, plus the source table. CC BY 4.0. Start with the [agent guide](AGENTS.md).

## Collections

One per layer of the GeoPackage. The record counts and the range of `SRC_DATE` (the
publication date of each record's original source; the source table has none) were measured at
build time. Each collection's README lists its sources and their dates.

| Collection | GeoPackage layer | Records | `SRC_DATE` range | Docs |
|---|---|---|---|---|
| [Oil and natural gas wells](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/wells/collection.json) | `Oil_and_Natural_Gas_Wells` | 4,537,369 | 2014-01-01 to 2025-02-10 | [README](wells/README.md) · [agent guide](wells/AGENTS.md) |
| [Oil and natural gas production (United States, 2022)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/production/collection.json) | `Oil_and_Natural_Gas_Production` | 870,921 | 2021-12-01 to 2024-10-17 | [README](production/README.md) · [agent guide](production/AGENTS.md) |
| [Machine-learning-derived well pads (North Africa)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/ml-well-pads/collection.json) | `ML_Oil_and_Natural_Gas_Well_Pads` | 8,992 | none | [README](ml-well-pads/README.md) · [agent guide](ml-well-pads/AGENTS.md) |
| [Offshore platforms](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/offshore-platforms/collection.json) | `Offshore_Platforms` | 3,903 | 2014-01-01 to 2025-02-03 | [README](offshore-platforms/README.md) · [agent guide](offshore-platforms/AGENTS.md) |
| [Tank batteries](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/tank-batteries/collection.json) | `Tank_Battery` | 132,219 | 2022-07-18 to 2025-02-03 | [README](tank-batteries/README.md) · [agent guide](tank-batteries/AGENTS.md) |
| [Injection and disposal facilities](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/injection-disposal/collection.json) | `Injection_and_Disposal` | 14,207 | 2014-01-01 to 2025-02-03 | [README](injection-disposal/README.md) · [agent guide](injection-disposal/AGENTS.md) |
| [Equipment and components](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/equipment-components/collection.json) | `Equipment_and_Components` | 98,047 | 2014-06-20 to 2025-02-02 | [README](equipment-components/README.md) · [agent guide](equipment-components/AGENTS.md) |
| [Natural gas flaring detections (VIIRS)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/flaring-detections/collection.json) | `Natural_Gas_Flaring_Detections` | 27,364 | 2026-09-14 to 2026-09-14 | [README](flaring-detections/README.md) · [agent guide](flaring-detections/AGENTS.md) |
| [Oil and natural gas pipelines](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/pipelines/collection.json) | `Oil_and_Natural_Gas_Pipelines` | 1,858,109 | 2014-01-01 to 2025-02-03 | [README](pipelines/README.md) · [agent guide](pipelines/AGENTS.md) |
| [Natural gas compressor stations](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/compressor-stations/collection.json) | `Natural_Gas_Compressor_Stations` | 12,156 | 2013-03-01 to 2025-02-03 | [README](compressor-stations/README.md) · [agent guide](compressor-stations/AGENTS.md) |
| [Gathering and processing facilities](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/gathering-processing/collection.json) | `Gathering_and_Processing` | 10,396 | 2014-01-01 to 2025-02-03 | [README](gathering-processing/README.md) · [agent guide](gathering-processing/AGENTS.md) |
| [Other stations (metering, regulating, pumping)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/stations-other/collection.json) | `Stations_Other` | 8,468 | 2013-03-01 to 2025-02-02 | [README](stations-other/README.md) · [agent guide](stations-other/AGENTS.md) |
| [Petroleum terminals](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/petroleum-terminals/collection.json) | `Petroleum_Terminals` | 3,661 | 2014-01-01 to 2025-02-03 | [README](petroleum-terminals/README.md) · [agent guide](petroleum-terminals/AGENTS.md) |
| [LNG facilities](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/lng-facilities/collection.json) | `LNG_Facilities` | 547 | 2024-09-01 to 2024-09-01 | [README](lng-facilities/README.md) · [agent guide](lng-facilities/AGENTS.md) |
| [Crude oil refineries](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/refineries/collection.json) | `Crude_Oil_Refineries` | 692 | 2006-01-01 to 2025-02-03 | [README](refineries/README.md) · [agent guide](refineries/AGENTS.md) |
| [Oil and natural gas fields](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/fields/collection.json) | `Oil_and_Natural_Gas_Fields` | 17,742 | 2005-05-20 to 2025-02-04 | [README](fields/README.md) · [agent guide](fields/AGENTS.md) |
| [Oil and natural gas license blocks](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/license-blocks/collection.json) | `Oil_and_Natural_Gas_License_Blocks` | 2,833 | 2014-01-01 to 2025-01-29 | [README](license-blocks/README.md) · [agent guide](license-blocks/AGENTS.md) |
| [Oil and natural gas basins](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/basins/collection.json) | `Oil_and_Natural_Gas_Basins` | 709 | 1994-03-01 to 2024-11-01 | [README](basins/README.md) · [agent guide](basins/AGENTS.md) |
| [Data sources (Data_Catalog)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/ogim/data-catalog/collection.json) | `Data_Catalog` | 208 | none | [README](data-catalog/README.md) · [agent guide](data-catalog/AGENTS.md) |

The pipelines add up to about 2,595,746 km (geodesic length of the geometries, measured at
build time).

## Known gaps

- **Russian compressor stations.** The 2023 article: "The current version of the publicly
  available OGIM database does not include compressor station locations for the Russian
  Federation", and future updates "may include these datasets when appropriate permissions to
  make them publicly accessible are obtained". In v3.1 the compressor-stations layer holds
  stations in 7 countries only: `CANADA`, `UNITED STATES OF AMERICA`, `ARGENTINA`, `MEXICO`, `BOLIVIA`, `BRAZIL`, `VENEZUELA`.
- **Reporting gaps.** EDF's v2.7 README, on tank batteries: "many states and provinces do not
  publish locations of tank batteries; for this layer in particular, lack of tanks in O&G
  producing regions most likely implies a gap in reporting rather than the absence of
  infrastructure." Read a short country list in any collection README the same way.
- **Old sources.** The Zenodo record: "Some records may contain out-of-date information, for
  example, if a facility's status has changed since we last visited a data source." Each
  record's `SRC_DATE` says when its source was published; the collection READMEs show which
  layers rest on old sources.
- **Narrow layers.** Production covers one year in one country, and the machine-learning well
  pads cover three countries; their READMEs give the measured scope.
- **Encoding.** EDF's v2.7 README: "Various records in Argentina contain improperly encoded
  characters", due to "corrupted information in the original dataset". Values are copied as
  published.
- **Undocumented v3 columns.** v3.1 adds data quality scores, production volumes, yearly flaring
  volumes and the well-pad detection columns. EDF has not published a schema for them (the v3
  article is in review); the column descriptions say what is known and what is not.

## Core columns

Most layers share these columns (each collection's README lists the ones it has, then its own).
The descriptions quote EDF's v2.7 README unless they say otherwise.

| Column | Type | In layers | Description |
|---|---|---|---|
| `OGIM_ID` | int64 | 18 of 18 | README: "Unique identifier for each record in the geopackage. Values do not repeat across infrastructure categories." EDF does not say whether an id is kept from one OGIM version to the next. |
| `CATEGORY` | string | 18 of 18 | README: "Category of O&G infrastructure to which the record belongs." One value per collection. |
| `REGION` | string | 18 of 18 | README: "World region in which the record lies. When possible, region aligns with the IEA's Energy Region classifications." |
| `COUNTRY` | string | 18 of 18 | README: "Country in which the record resides. Where possible, country name matches the UN Member State list." Lines and polygons in two or more countries list them comma-separated, in alphabetical order (README). |
| `STATE_PROV` | string | 18 of 18 | README: "State or province in which the record resides." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `SRC_REF_ID` | string | 18 of 18 | README: "ID number(s) linking the record to its corresponding source in the “Data_Catalog” table." Text; several ids are comma-separated (with or without a space) when attributes came from different sources. Join to `SRC_ID` in the data-catalog collection (the catalog guide has the recipe). |
| `SRC_DATE` | string | 17 of 18 | README: "Publication date of the record's original data source". When attributes came from two or more sources, "the most recent source date is listed". Text, YYYY-MM-DD. Missing dates are 1900-01-01 (README: "a generic date of “1900-01-01” to date/datetime attributes"); an incomplete source date is filled with 01 (README: "if a source indicates a facility was installed in the year 2017, we record this date as “2017-01-01.”"). |
| `ON_OFFSHORE` | string | 17 of 18 | README: "Indicates whether the record lies onshore, offshore, or both." `ONSHORE`, `OFFSHORE` or `ONSHORE, OFFSHORE` (lines and polygons only). |
| `OPERATOR` | string | 17 of 18 | README: "Name of the asset's operator, according to the orginal [sic] source at time of publication." Not standardized: "No modifications have been made to standardize operator names or associate subsidiaries with parent companies." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `FAC_NAME` | string | 14 of 18 | README: "Name of the infrastructure asset." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `FAC_ID` | string | 14 of 18 | README: "Unique ID used by the original source agency to identify the infrastructure asset." Not unique in OGIM. Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `FAC_TYPE` | string | 14 of 18 | README: "Detailed information on type of facility." Free text. Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `FAC_STATUS` | string | 14 of 18 | README: "Operational status of the infrastructure asset, according to the original source." The README: "FAC_STATUS of “N/A” cannot be assumed to mean active or inactive." |
| `OGIM_STATUS` | string | 13 of 18 | README: "Standardized version of FAC_STATUS, created by the OGIM authors to “bin” statuses reported by the original source into categories." Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `INSTALL_DATE` | string | 11 of 18 | README (as `INSTL_DATE`): "Date the facility or asset was installed". Text, YYYY-MM-DD. Missing dates are 1900-01-01 (README: "a generic date of “1900-01-01” to date/datetime attributes"); an incomplete source date is filled with 01 (README: "if a source indicates a facility was installed in the year 2017, we record this date as “2017-01-01.”"). |
| `COMMODITY` | string | 11 of 18 | README: "Hydrocarbon(s) contained in the infrastructure." Free text. Missing values are "N/A" (README: "assigning “N/A” to string attributes"). |
| `LATITUDE` | float64 | 14 of 18 | README: "Latitude of Point features in decimal degrees." Copied as published; the collection README gives how far it sits from the geometry. |
| `LONGITUDE` | float64 | 14 of 18 | README: "Longitude of Point features in decimal degrees." Copied as published; the collection README gives how far it sits from the geometry. |
| `ATTRIBUTE_SCORE` | int64 | 12 of 18 | Attribute richness score, an integer from 0 to 6. Added in OGIM v3; EDF has not yet published a definition (the v3 article is in review). The 2023 article (section 2.3) describes the v2 scores; see the catalog guide. |
| `DATA_SOURCE_SCORE` | float64 | 12 of 18 | Source reliability score, 1 to 5 (5 most reliable in the 2023 article's scheme). Added in OGIM v3; EDF has not yet published a definition (the v3 article is in review). The 2023 article (section 2.3) describes the v2 scores; see the catalog guide. |
| `UPDATE_FREQUENCY_SCORE` | float64 | 12 of 18 | Update frequency score, 1 to 5 (5 for sources updated daily to monthly in the 2023 article's scheme). Added in OGIM v3; EDF has not yet published a definition (the v3 article is in review). The 2023 article (section 2.3) describes the v2 scores; see the catalog guide. |
| `AGGREGATE_QUALITY_SCORE` | float64 | 12 of 18 | Normalized aggregate data quality score, 0 to 1 (higher is better). In v3.1 it equals the mean of ATTRIBUTE_SCORE/6, (DATA_SOURCE_SCORE-1)/4 and (UPDATE_FREQUENCY_SCORE-1)/4, derived here from the values (a claim check in the catalog guide tests it). Added in OGIM v3; EDF has not yet published a definition (the v3 article is in review). The 2023 article (section 2.3) describes the v2 scores; see the catalog guide. |

## The source

EDF publishes OGIM on Zenodo as one GeoPackage per version, all under the concept DOI
[10.5281/zenodo.7466757](https://doi.org/10.5281/zenodo.7466757). This mirror converts
[v3.1](https://zenodo.org/records/24505991) (published 2026-11-24, `OGIM_v3.1.gpkg`,
3,794,464,768 bytes). EDF describes the database as "a global, spatially explicit, and
granular dataset of oil and gas infrastructure" (Zenodo record). The column schema is
documented in the [README of v2.7](https://zenodo.org/records/15103476/files/README_OGIM_v2.7_20250328.pdf), the newest version that ships one.

## License and citation

The OGIM database is licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): the Zenodo record's licence
field is `cc-by-4.0` for this and every earlier version. This catalog's converted files, styles,
the data layer of the thumbnails and the documentation are shared under CC BY 4.0 too. The
thumbnails draw the data over the Esri World Light Gray Base basemap: Esri, HERE, Garmin, (c) OpenStreetMap contributors, and the GIS user community; that basemap is Esri's, under Esri's terms,
and not covered by CC BY 4.0.

The Zenodo record: "Please cite these papers when using this version of the database":

> O’Brien, M.A., Omara, M., Himmelberger, A., Weatherby, K., Ramachandran, N., Irvin, J.A., Gautam, R. A global update to the oil and gas infrastructure mapping database for methane emissions assessment - OGIM v3 [In review], 2026

> Omara, M., Gautam, R., O'Brien, M., Himmelberger, A., Franco, A., Meisenhelder, K., Hauser, G., Lyon, D., Chulakadabba, A., Miller, C., Franklin, J., Wofsy, S., and Hamburg, S.: Developing a spatially explicit global oil and gas infrastructure database for characterizing methane emission sources at high resolution, Earth Syst. Sci. Data, 15, 3761–3790, https://doi.org/10.5194/essd-15-3761-2023, 2023.

The second is given as published in Earth System Science Data; the Zenodo record cites it as
*Earth Syst. Sci. Data Discuss.* with the same DOI.

## Contact

The mirror is maintained in [portolan-mirrors/ogim](https://github.com/portolan-mirrors/ogim) and answers
[portolan-data#43](https://github.com/portolan-sdi/portolan-data/issues/43). Report a problem in its [issue tracker](https://github.com/portolan-mirrors/ogim/issues), or write to
nissim@radiant.earth. Questions about the data itself go to EDF: the Zenodo record names Mark Omara as the
point of contact.
