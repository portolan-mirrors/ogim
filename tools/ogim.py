"""Shared facts about the OGIM database, used by the build, the catalog
generator, the sync job and the tests.

Every fact here is quoted from the Zenodo record of the version mirrored, the
articles EDF asks users to cite, or EDF's earlier release documentation
(README_OGIM_v2.7_20250328.pdf on Zenodo record 15103476), and says which.
"""
from __future__ import annotations

ZENODO = "https://zenodo.org"
ZENODO_API = f"{ZENODO}/api/records"
# The concept record: every OGIM version on Zenodo is a version of it, and
# /api/records/<any version>/versions/latest redirects to the newest one.
CONCEPT_ID = "7466757"
CONCEPT_DOI = "10.5281/zenodo.7466757"
USER_AGENT = "portolan-mirror-sync/1.0 (+https://github.com/portolan-mirrors/ogim)"

LICENSE_ID = "CC-BY-4.0"
LICENSE_ZENODO = "cc-by-4.0"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
LICENSE_NAME = "Creative Commons Attribution 4.0 International (CC BY 4.0)"

PAPER_DOI = "10.5194/essd-15-3761-2023"
PAPER_URL = f"https://doi.org/{PAPER_DOI}"
# The two works the Zenodo record asks users to cite ("Please cite these
# papers when using this version of the database"), as the record gives them.
CITATION_V3 = ("O\u2019Brien, M.A., Omara, M., Himmelberger, A., Weatherby, K., Ramachandran, N., "
               "Irvin, J.A., Gautam, R. A global update to the oil and gas infrastructure "
               "mapping database for methane emissions assessment - OGIM v3 [In review], 2026")
CITATION_2023 = ("Omara, M., Gautam, R., O'Brien, M., Himmelberger, A., Franco, A., "
                 "Meisenhelder, K., Hauser, G., Lyon, D., Chulakadabba, A., Miller, C., "
                 "Franklin, J., Wofsy, S., and Hamburg, S.: Developing a spatially explicit "
                 "global oil and gas infrastructure database for characterizing methane "
                 "emission sources at high resolution, Earth Syst. Sci. Data, 15, 3761\u20133790, "
                 "https://doi.org/10.5194/essd-15-3761-2023, 2023.")
ATTRIBUTION = "OGIM database, Environmental Defense Fund (EDF) and MethaneSAT, LLC"
EDF_URL = "https://www.edf.org/"
METHANESAT_URL = "https://www.methanesat.org/"
README_V27 = f"{ZENODO}/records/15103476/files/README_OGIM_v2.7_20250328.pdf"
SOURCES_V27 = f"{ZENODO}/records/15103476/files/OGIM_v2.7_Data_Source_References.pdf"

# The README of v2.7 (the newest release with a README; v3.0 and v3.1 ship
# only the GeoPackage) and the 2023 article, quoted where a column or a
# layer is described. "README" below means README_V27.
QUOTE_SOURCE = "README_OGIM_v2.7_20250328.pdf, Supplement 1"

# Status values: the standardized OGIM_STATUS bins the README lists as valid,
# in a fixed colour each, so a status keeps its colour across collections.
STATUS_COLOURS = {
    "OPERATIONAL": "#1a9850", "PRODUCING": "#1a9850", "INJECTING": "#66bd63",
    "COMPLETED": "#a6d96a", "DRILLING": "#fdae61", "UNDER CONSTRUCTION": "#fdae61",
    "PERMITTING": "#fee08b", "PROPOSED": "#fee08b",
    "STORAGE, MAINTENANCE, OR OBSERVATION": "#80cdc1", "INACTIVE": "#f46d43",
    "ABANDONED": "#a50026", "OTHER": "#8073ac", "N/A": "#bdbdbd",
}

PALETTES: dict[str, dict] = {
    "OGIM_STATUS": STATUS_COLOURS,
    "DRILL_TYPE": {"VERTICAL": "#4575b4", "HORIZONTAL": "#d73027", "DIRECTIONAL": "#fdae61",
                   "CONVENTIONAL": "#74add1", "SLANT": "#fee090", "DEVIATED": "#f46d43",
                   "_other": "#bdbdbd"},
    "ENTITY_TYPE": {"WELL": "#2166ac", "LEASE": "#b2182b", "PRODUCTION REPORTING UNIT": "#5aae61"},
    "FAC_TYPE@lng-facilities": {"IMPORT": "#2c7fb8", "EXPORT": "#d95f0e"},
    "FAC_TYPE@flaring-detections": {"OIL": "#e6550d", "GAS": "#3182bd", "LNG": "#756bb1",
                                    "N/A": "#969696"},
    "ON_OFFSHORE": {"ONSHORE": "#c2a878", "OFFSHORE": "#3a7bbf", "ONSHORE, OFFSHORE": "#6a9a5b"},
}


def colour_for(column: str, value, cid: str | None = None) -> str | None:
    pal = PALETTES.get(f"{column}@{cid}") or PALETTES.get(column) or {}
    if value in pal:
        return pal[value]
    return pal.get("_other")


# Tippecanoe settings by kind. Small layers keep every feature at every zoom.
# Dense layers drop the densest features only where a tile would exceed the
# size limit, at low zooms; at the maximum zoom every feature is present
# (--extend-zooms-if-still-dropping), and clients overzoom beyond it.
def tippecanoe_args(kind: str) -> list[str]:
    if kind == "point-small":
        return ["-Z0", "-z12", "-r1", "--no-feature-limit", "--no-tile-size-limit"]
    if kind == "point-dense":
        return ["-Z0", "-z13", "-r1", "--drop-densest-as-needed",
                "--extend-zooms-if-still-dropping"]
    if kind == "line-dense":
        return ["-Z0", "-z13", "--drop-densest-as-needed", "--extend-zooms-if-still-dropping"]
    if kind == "polygon":
        return ["-Z0", "-z11", "--no-feature-limit", "--no-tile-size-limit",
                "--detect-shared-borders"]
    raise ValueError(kind)


# Numeric columns a style classes; the build measures their distribution.
NUMERIC_STYLED = ["PIPE_DIAMETER_MM", "SITE_HP", "LIQ_CAPACITY_BPD", "GAS_THROUGHPUT_MMCFD",
                  "MMCF_2025", "GAS_MCF", "OIL_BBL", "AREA_KM2", "BBOX_SCORE_GOOGLE",
                  "AGGREGATE_QUALITY_SCORE"]

TILE_COLUMNS_COMMON = ["OGIM_ID", "COUNTRY", "OPERATOR", "OGIM_STATUS", "SRC_DATE",
                       "AGGREGATE_QUALITY_SCORE", "FAC_NAME", "FAC_TYPE", "NAME"]

# Every GeoPackage layer, in catalog order, and the collection it becomes.
# `what` is the README's description of the infrastructure category ("Descriptions
# of infrastructure categories in v2.7"), quoted; None where the README has
# none (layers new in v3).
LAYERS: dict[str, dict] = {
    "Oil_and_Natural_Gas_Wells": {
        "id": "wells", "title": "Oil and natural gas wells", "category": "OIL AND NATURAL GAS WELLS",
        "kind": "point-dense", "geometry_types": ["Point"],
        "tile_columns": ["DRILL_TYPE", "SPUD_DATE"],
        "styled": ["OGIM_STATUS", "DRILL_TYPE"], "profile": ["OGIM_STATUS", "DRILL_TYPE"],
        "styles": ["status", "drill-type", "quality"], "default": "status",
        "what": ("contains point locations of O&G wellheads. Wellheads are located on well sites "
                 "and each well site may have one or multiple wellheads. Wellheads may produce "
                 "oil, gas, or both. The facility status attribute indicates the operating "
                 "status of each wellhead. Other well types that assist with O&G operations "
                 "(e.g., water injection, salt injection) are included in this layer, and are "
                 "indicated by their FAC_TYPE attribute where available."),
    },
    "Oil_and_Natural_Gas_Production": {
        "id": "production", "title": "Oil and natural gas production (United States, 2022)",
        "category": "OIL AND NATURAL GAS PRODUCTION",
        "kind": "point-dense", "geometry_types": ["Point"],
        "tile_columns": ["ENTITY_TYPE", "OIL_BBL", "GAS_MCF", "PROD_YEAR"],
        "styled": ["ENTITY_TYPE"], "profile": ["ENTITY_TYPE", "PROD_YEAR", "STATE_PROV"],
        "styles": ["gas", "oil", "entity-type"], "default": "gas",
        "what": None,
    },
    "ML_Oil_and_Natural_Gas_Well_Pads": {
        "id": "ml-well-pads", "title": "Machine-learning-derived well pads (North Africa)",
        "category": "MACHINE LEARNING-DERIVED WELL PADS",
        "kind": "polygon", "geometry_types": ["Polygon"],
        "tile_columns": ["BBOX_SCORE_GOOGLE", "VERIFIED_ML_GOOGLE"],
        "styled": [], "profile": ["COUNTRY", "VERIFIED_ML_GOOGLE"],
        "styles": ["detection-score"], "default": "detection-score",
        "what": None,
    },
    "Offshore_Platforms": {
        "id": "offshore-platforms", "title": "Offshore platforms", "category": "OFFSHORE PLATFORMS",
        "kind": "point-small", "geometry_types": ["Point"],
        "styled": ["OGIM_STATUS"], "profile": ["OGIM_STATUS", "COMMODITY"],
        "styles": ["status", "quality", "source-age"], "default": "source-age",
        "what": ("offshore production, gathering, and processing facilities, which could include "
                 "an offshore drilling platform (a rig positioned above an offshore well), or a "
                 "central processing platform (where hydrocarbons are processed or refined "
                 "offshore before transit elsewhere). Offshore platforms may produce oil, gas, "
                 "or both."),
    },
    "Tank_Battery": {
        "id": "tank-batteries", "title": "Tank batteries", "category": "TANK BATTERIES",
        "kind": "point-dense", "geometry_types": ["Point"],
        "styled": ["OGIM_STATUS"], "profile": ["OGIM_STATUS"],
        "styles": ["status", "quality"], "default": "quality",
        "what": ("a system or group of storage tanks receiving oil and gas produced from one or "
                 "multiple wellheads. May be located at a well site or at a major O&G "
                 "gathering/processing facility (e.g., central gathering facility, compressor "
                 "station and processing plant). Please note that many states and provinces do "
                 "not publish locations of tank batteries; for this layer in particular, lack of "
                 "tanks in O&G producing regions most likely implies a gap in reporting rather "
                 "than the absence of infrastructure."),
    },
    "Injection_and_Disposal": {
        "id": "injection-disposal", "title": "Injection and disposal facilities",
        "category": "INJECTION AND DISPOSAL",
        "kind": "point-small", "geometry_types": ["Point"],
        "styled": ["OGIM_STATUS"], "profile": ["OGIM_STATUS"],
        "styles": ["status", "quality"], "default": "status",
        "what": ("facilities used to safely dispose O&G waste, for example, via injection into "
                 "deep, confined rock formations."),
    },
    "Equipment_and_Components": {
        "id": "equipment-components", "title": "Equipment and components",
        "category": "EQUIPMENT AND COMPONENTS",
        "kind": "point-small", "geometry_types": ["Point"],
        "styled": ["OGIM_STATUS"], "profile": ["OGIM_STATUS", "FAC_TYPE"],
        "styles": ["quality", "status"], "default": "quality",
        "what": ("locations of O&G equipment and components at larger facilities (e.g., valves "
                 "and dehydrators)."),
    },
    "Natural_Gas_Flaring_Detections": {
        "id": "flaring-detections", "title": "Natural gas flaring detections (VIIRS)",
        "category": "NATURAL GAS FLARING DETECTIONS",
        "kind": "point-small", "geometry_types": ["Point"],
        "tile_columns": ["MMCF_2025", "MMCF_2024", "MMCF_2012"],
        "styled": ["FAC_TYPE"], "profile": ["FAC_TYPE"],
        "styles": ["flared-2025", "flare-type"], "default": "flared-2025",
        "what": ("locations of a facility or cluster of facilities where natural gas flaring has "
                 "been detected based on observations from the Visible Infrared Imaging "
                 "Radiometer Suite (VIIRS) satellite instrument. Gas flaring can occur at a wide "
                 "variety of oil and gas facilities, including well sites, offshore platforms, "
                 "compressor stations, processing plants, refineries and LNG facilities."),
    },
    "Oil_and_Natural_Gas_Pipelines": {
        "id": "pipelines", "title": "Oil and natural gas pipelines",
        "category": "OIL AND NATURAL GAS PIPELINES",
        "kind": "line-dense", "geometry_types": ["MultiLineString", "MultiLineString Z"],
        "tile_columns": ["PIPE_DIAMETER_MM", "COMMODITY", "PIPE_LENGTH_KM"],
        "styled": ["OGIM_STATUS"], "profile": ["OGIM_STATUS", "FAC_TYPE", "PIPE_MATERIAL"],
        "measures": ["length_km"],
        "styles": ["diameter", "status", "quality"], "default": "diameter",
        "what": "pipelines that transport crude oil or natural gas.",
    },
    "Natural_Gas_Compressor_Stations": {
        "id": "compressor-stations", "title": "Natural gas compressor stations",
        "category": "NATURAL GAS COMPRESSOR STATIONS",
        "kind": "point-small", "geometry_types": ["Point"],
        "tile_columns": ["SITE_HP"],
        "styled": ["OGIM_STATUS"], "profile": ["OGIM_STATUS", "FAC_TYPE"],
        "styles": ["status", "horsepower", "quality"], "default": "horsepower",
        "what": ("natural gas compressor stations regulate the flow and pressure of natural gas "
                 "for pipeline transportation of natural gas (e.g., within and across states). "
                 "Often, but not always, these stations are located at points along a "
                 "transportation pipeline."),
    },
    "Gathering_and_Processing": {
        "id": "gathering-processing", "title": "Gathering and processing facilities",
        "category": "GATHERING AND PROCESSING",
        "kind": "point-small", "geometry_types": ["Point"],
        "tile_columns": ["GAS_CAPACITY_MMCFD", "GAS_THROUGHPUT_MMCFD"],
        "styled": ["OGIM_STATUS"], "profile": ["OGIM_STATUS", "FAC_TYPE"],
        "styles": ["status", "gas-throughput", "quality"], "default": "gas-throughput",
        "what": ("facilities designed to \u201cgather\u201d and treat or process O&G products, for "
                 "example, to produce pipeline-quality natural gas, or remove impurities and "
                 "other entrained hydrocarbons in the oil and gas stream. Examples include "
                 "natural gas processing plants, central gathering facilities, and crude oil "
                 "treatment facilities."),
    },
    "Stations_Other": {
        "id": "stations-other", "title": "Other stations (metering, regulating, pumping)",
        "category": "STATIONS - OTHER",
        "kind": "point-small", "geometry_types": ["Point"],
        "styled": ["OGIM_STATUS"], "profile": ["OGIM_STATUS", "FAC_TYPE", "COMMODITY"],
        "styles": ["status", "quality"], "default": "status",
        "what": ("includes some \u201cminor\u201d O&G facility types, such as metering and "
                 "regulating stations, POL (petroleum, oil, and lubricants) pumping stations, "
                 "and LACT (lease automatic custody transfer units). These types of facilities "
                 "may be collocated with other major O&G gathering and processing facilities, "
                 "e.g., compressor stations and processing plants."),
    },
    "Petroleum_Terminals": {
        "id": "petroleum-terminals", "title": "Petroleum terminals", "category": "PETROLEUM TERMINALS",
        "kind": "point-small", "geometry_types": ["Point"],
        "tile_columns": ["LIQ_CAPACITY_BPD", "COMMODITY"],
        "styled": ["OGIM_STATUS"], "profile": ["OGIM_STATUS", "FAC_TYPE", "COMMODITY"],
        "styles": ["status", "liquids-capacity", "quality"], "default": "liquids-capacity",
        "what": ("a facility that stores crude oil and refined petroleum products. Often, but not "
                 "always, found co-located with a marine port or at the start of a pipeline "
                 "system. Can be collocated with refineries, LNG facilities, and other major O&G "
                 "facilities where O&G processing occurs."),
    },
    "LNG_Facilities": {
        "id": "lng-facilities", "title": "LNG facilities", "category": "LNG FACILITIES",
        "kind": "point-small", "geometry_types": ["Point"],
        "tile_columns": ["GAS_CAPACITY_MMCFD"],
        "styled": ["OGIM_STATUS", "FAC_TYPE"], "profile": ["OGIM_STATUS", "FAC_TYPE"],
        "styles": ["import-export", "status"], "default": "import-export",
        "what": ("export and import liquified natural gas (LNG) facilities that treat and "
                 "condense natural gas into a liquid form to facilitate the material\u2019s "
                 "transport or sale. Often, but not always, these facilities are found near "
                 "bodies of water and handle LNG transported by sea."),
    },
    "Crude_Oil_Refineries": {
        "id": "refineries", "title": "Crude oil refineries", "category": "CRUDE OIL REFINERIES",
        "kind": "point-small", "geometry_types": ["Point"],
        "tile_columns": ["LIQ_CAPACITY_BPD"],
        "styled": ["OGIM_STATUS"], "profile": ["OGIM_STATUS"],
        "styles": ["capacity", "status"], "default": "capacity",
        "what": ("crude oil refineries convert crude oil and other hydrocarbons into useful "
                 "petroleum-based products, including, for example, production of "
                 "transportation fuels, such as diesel and gasoline."),
    },
    "Oil_and_Natural_Gas_Fields": {
        "id": "fields", "title": "Oil and natural gas fields", "category": "OIL AND NATURAL GAS FIELDS",
        "kind": "polygon", "geometry_types": ["MultiPolygon", "Polygon", "MultiPolygon Z", "Polygon Z"],
        "tile_columns": ["RESERVOIR_TYPE", "ON_OFFSHORE", "AREA_KM2"],
        "styled": ["ON_OFFSHORE"], "profile": ["RESERVOIR_TYPE", "ON_OFFSHORE"],
        "styles": ["source-age", "on-offshore"], "default": "source-age",
        "what": ("a surface area above a particular pool of oil/gas reserves, where exploration "
                 "or extraction occurs."),
    },
    "Oil_and_Natural_Gas_License_Blocks": {
        "id": "license-blocks", "title": "Oil and natural gas license blocks",
        "category": "OIL AND NATURAL GAS LICENSE BLOCKS",
        "kind": "polygon", "geometry_types": ["MultiPolygon", "Polygon", "MultiPolygon Z", "Polygon Z"],
        "tile_columns": ["ON_OFFSHORE", "AREA_KM2"],
        "styled": ["ON_OFFSHORE"], "profile": ["ON_OFFSHORE", "RESERVOIR_TYPE"],
        "styles": ["on-offshore", "source-age"], "default": "on-offshore",
        "what": ("a surface area where a company or joint venture has been given the rights to "
                 "explore or extract O&G resources."),
    },
    "Oil_and_Natural_Gas_Basins": {
        "id": "basins", "title": "Oil and natural gas basins", "category": "OIL AND NATURAL GAS BASINS",
        "kind": "polygon", "geometry_types": ["MultiPolygon", "Polygon"],
        "tile_columns": ["ON_OFFSHORE", "AREA_KM2"],
        "styled": ["ON_OFFSHORE"], "profile": ["ON_OFFSHORE"],
        "styles": ["area", "on-offshore"], "default": "area",
        "what": ("a geological province, whose bounds are usually defined by the extent of "
                 "certain rock formations above or below the surface."),
    },
}
# The source table: no geometry, one row per source (README, "Database
# structure"). A plain Parquet collection.
CATALOG_LAYER = "Data_Catalog"
CATALOG_ID = "data-catalog"
COLLECTION_IDS = [s["id"] for s in LAYERS.values()] + [CATALOG_ID]

# Column descriptions. "README" quotes are from Supplement 1 or 2 of the v2.7
# README (the newest schema EDF has published); columns new in v3 that EDF has
# not documented say so and describe only what the values show. Every column
# a layer carries must be here: the build stops on one that is not.
MISSING_TEXT = " Missing values are \"N/A\" (README: \"assigning \u201cN/A\u201d to string attributes\")."
MISSING_NUM = " Missing values are -999 (README: \"-999 to numerical attributes\")."
MISSING_DATE = (" Text, YYYY-MM-DD. Missing dates are 1900-01-01 (README: \"a generic date of "
                "\u201c1900-01-01\u201d to date/datetime attributes\"); an incomplete source date is "
                "filled with 01 (README: \"if a source indicates a facility was installed in the "
                "year 2017, we record this date as \u201c2017-01-01.\u201d\").")
SCORE_NOTE = (" Added in OGIM v3; EDF has not yet published a definition (the v3 article is in "
              "review). The 2023 article (section 2.3) describes the v2 scores; see the catalog "
              "guide.")
COLUMNS: dict[str, str] = {
    "OGIM_ID": ("README: \"Unique identifier for each record in the geopackage. Values do not "
                "repeat across infrastructure categories.\" EDF does not say whether an id is kept from one OGIM version to the next."),
    "CATEGORY": ("README: \"Category of O&G infrastructure to which the record belongs.\" One "
                 "value per collection."),
    "REGION": ("README: \"World region in which the record lies. When possible, region aligns "
               "with the IEA's Energy Region classifications.\""),
    "COUNTRY": ("README: \"Country in which the record resides. Where possible, country name "
                "matches the UN Member State list.\" Lines and polygons in two or more countries "
                "list them comma-separated, in alphabetical order (README)."),
    "STATE_PROV": ("README: \"State or province in which the record resides.\"" + MISSING_TEXT),
    "SRC_REF_ID": ("README: \"ID number(s) linking the record to its corresponding source in the "
                   "\u201cData_Catalog\u201d table.\" Text; several ids are comma-separated (with or "
                   "without a space) when attributes came from different sources. Join to "
                   "`SRC_ID` in the data-catalog collection (the catalog guide has the recipe)."),
    "SRC_DATE": ("README: \"Publication date of the record's original data source\". When "
                 "attributes came from two or more sources, \"the most recent source date is "
                 "listed\"." + MISSING_DATE),
    "ON_OFFSHORE": ("README: \"Indicates whether the record lies onshore, offshore, or both.\" "
                    "`ONSHORE`, `OFFSHORE` or `ONSHORE, OFFSHORE` (lines and polygons only)."),
    "FAC_NAME": "README: \"Name of the infrastructure asset.\"" + MISSING_TEXT,
    "FAC_ID": ("README: \"Unique ID used by the original source agency to identify the "
               "infrastructure asset.\" Not unique in OGIM." + MISSING_TEXT),
    "FAC_TYPE": "README: \"Detailed information on type of facility.\" Free text." + MISSING_TEXT,
    "FAC_STATUS": ("README: \"Operational status of the infrastructure asset, according to the "
                   "original source.\" The README: \"FAC_STATUS of \u201cN/A\u201d cannot be assumed "
                   "to mean active or inactive.\""),
    "OGIM_STATUS": ("README: \"Standardized version of FAC_STATUS, created by the OGIM authors to "
                    "\u201cbin\u201d statuses reported by the original source into categories.\""
                    + MISSING_TEXT),
    "OPERATOR": ("README: \"Name of the asset's operator, according to the orginal [sic] source at "
                 "time of publication.\" Not standardized: \"No modifications have been made to "
                 "standardize operator names or associate subsidiaries with parent companies.\""
                 + MISSING_TEXT),
    "INSTALL_DATE": ("README (as `INSTL_DATE`): \"Date the facility or asset was installed\"."
                     + MISSING_DATE),
    "SPUD_DATE": ("README: \"Date that well was first spudded (i.e., drilling began)\"."
                  + MISSING_DATE + " A few rows hold 1899 dates, copied as published."),
    "COMP_DATE": ("README: \"Date that well construction was completed\"." + MISSING_DATE
                  + " Some rows hold 1899-12-30, a spreadsheet zero date, copied as published."),
    "DRILL_TYPE": ("README: \"Drilling direction of the well.\" The README: \"\u2018Conventional\u2019 "
                   "indicates a vertical well; \u2018Unconventional\u2019 indicates a horizontal or "
                   "hydraulic fracturing well.\"" + MISSING_TEXT),
    "COMMODITY": "README: \"Hydrocarbon(s) contained in the infrastructure.\" Free text." + MISSING_TEXT,
    "LIQ_CAPACITY_BPD": ("README: \"Facility capacity for O&G liquids, in barrels per day.\""
                         + MISSING_NUM),
    "LIQ_THROUGHPUT_BPD": ("README: \"Facility throughput for O&G liquids, in barrels per day.\""
                           + MISSING_NUM),
    "GAS_CAPACITY_MMCFD": ("README: \"Facility capacity for natural gas, in million cubic ft. per "
                           "day.\"" + MISSING_NUM),
    "GAS_THROUGHPUT_MMCFD": ("README: \"Facility througput [sic] for natural gas, in million cubic "
                             "ft. per day.\"" + MISSING_NUM),
    "NUM_STORAGE_TANKS": "README: \"Number of storage tanks at the facility.\"" + MISSING_NUM,
    "NUM_COMPR_UNITS": "README: \"Number of compressor units present at facility.\"" + MISSING_NUM,
    "SITE_HP": "README: \"Horsepower of the facility.\"" + MISSING_NUM,
    "PIPE_DIAMETER_MM": "README: \"Pipeline diameter in millimeters.\"" + MISSING_NUM,
    "PIPE_LENGTH_KM": ("README: \"Length of pipeline feature in kilometers.\" \"Pipeline length is "
                       "calculated for each feature in GIS by the OGIM authors, even if the "
                       "original data source reports a length.\""),
    "PIPE_MATERIAL": ("README: \"Material that pipeline is made of.\" Free text (the README lists "
                      "the type as float; the values are text)." + MISSING_TEXT),
    "NAME": "README: \"The name of the basin, field, or license block.\"" + MISSING_TEXT,
    "AREA_KM2": ("README: \"Area of polygon in sq. kilometers.\" \"Area is calculated for each "
                 "feature in GIS by the OGIM authors, even if the original data source reports an "
                 "area.\" An integer in the basins layer, a real number elsewhere."),
    "RESERVOIR_TYPE": ("README: \"Hydrocarbon(s) produced by the reservoir, OR the phase of "
                       "production the reservoir is in.\" Free text, not standardized (`OIL FIELD` "
                       "and `OIL FIELDS` both occur)." + MISSING_TEXT),
    "LATITUDE": ("README: \"Latitude of Point features in decimal degrees.\" Copied as "
                 "published; the collection README gives how far it sits from the geometry."),
    "LONGITUDE": ("README: \"Longitude of Point features in decimal degrees.\" Copied as "
                  "published; the collection README gives how far it sits from the geometry."),
    "ATTRIBUTE_SCORE": ("Attribute richness score, an integer from 0 to 6." + SCORE_NOTE),
    "DATA_SOURCE_SCORE": ("Source reliability score, 1 to 5 (5 most reliable in the 2023 "
                          "article's scheme)." + SCORE_NOTE),
    "UPDATE_FREQUENCY_SCORE": ("Update frequency score, 1 to 5 (5 for sources updated daily to "
                               "monthly in the 2023 article's scheme)." + SCORE_NOTE),
    "AGGREGATE_QUALITY_SCORE": ("Normalized aggregate data quality score, 0 to 1 (higher is "
                                "better). In v3.1 it equals the mean of "
                                "ATTRIBUTE_SCORE/6, (DATA_SOURCE_SCORE-1)/4 and "
                                "(UPDATE_FREQUENCY_SCORE-1)/4, derived here from the values (a "
                                "claim check in the catalog guide tests it)." + SCORE_NOTE),
    "OIL_BBL": ("Oil produced in PROD_YEAR, barrels (the 2023 article converts production volumes "
                "to bbl). Added in OGIM v3 and not yet documented by EDF." + MISSING_NUM),
    "GAS_MCF": ("Natural gas produced in PROD_YEAR, thousand cubic feet (Mcf; the 2023 article "
                "converts gas volumes to Mcf). Added in OGIM v3 and not yet documented by EDF."
                + MISSING_NUM),
    "WATER_BBL": ("Produced water in PROD_YEAR, barrels. Added in OGIM v3 and not yet documented "
                  "by EDF; -999 (missing) in every row of this release." + MISSING_NUM),
    "CONDENSATE_BBL": ("Condensate produced in PROD_YEAR, barrels. Added in OGIM v3 and not yet "
                       "documented by EDF." + MISSING_NUM),
    "PROD_DAYS": ("Days of production reported for PROD_YEAR. Added in OGIM v3 and not yet "
                  "documented by EDF; values run from 0 to 366." + MISSING_NUM),
    "PROD_YEAR": "The year the production volumes cover. Added in OGIM v3.",
    "ENTITY_TYPE": ("What a production record's location stands for: `WELL`, `LEASE` or "
                    "`PRODUCTION REPORTING UNIT`. Added in OGIM v3 (the Zenodo record: production "
                    "data \"linked to well- or lease-level locations where available\")."),
    "MMCF_2012": None,  # filled below for every year
    "BBOX_SCORE_GOOGLE": ("A score from 0 to 1 on each machine-learning well pad. Added in OGIM "
                          "v3; EDF has not documented what it measures, so read it as a ranking "
                          "within this layer, not as a probability."),
    "VERIFIED_ML_GOOGLE": ("A true/false flag on each machine-learning well pad. Added in OGIM "
                           "v3; EDF has not documented it. True in every row of this release."),
    # Data_Catalog (README Supplement 2)
    "SRC_ID": "README: \"Identification number unique to the particular data source.\"",
    "SRC_URL": ("README: \"URL to the webpage that describes the data and offers it for "
                "download.\" Null for the OGIM team's own edits (SRC_ID 300). Some links are "
                "dead (see NOTES)."),
    "SRC_NAME": "README: \"Source agency or name (written out fully).\"",
    "SRC_ALIAS": ("README: \"Optional short-name for source; may be an abbreviation of the source "
                  "agency, or the name/username of the original data author.\" The text `None` "
                  "occurs where there is no alias."),
    "SRC_TYPE": ("README: \"General categorization of the source type, as determined by OGIM "
                 "team.\""),
    "SRC_YEAR": "README: \"Year that source was published.\"",
    "SRC_MNTH": "README: \"Month that source was published.\"",
    "PUB_PRIV": "README: \"Public availability of data.\" `PUBLIC` in every row of this release.",
    "PROD_DATA": ("README: \"Does the original data source report O&G production values?\" 0 or "
                  "1."),
    "UPDATE_FREQ": "README: \"Frequency with which the source is usually updated.\"",
    "LASTVISIT": ("README: \"Date on which an EDF analyst last visited the source URL; YYYY-MM-DD "
                  "format.\" Text."),
    "NOTES": ("README: \"Internal notes about the source or its contents.\" The text `None` "
              "occurs where there is no note."),
}
for _y in range(2012, 2026):
    COLUMNS[f"MMCF_{_y}"] = (f"Gas flared at this location in {_y}, in million cubic feet "
                             "(MMcf, as the column name says). Added in OGIM v3 and not yet "
                             "documented by EDF. The layer's source, Data_Catalog source 301 "
                             "(GLOBAL GAS FLARING DATA, World Bank), notes that it derives from "
                             "VIIRS satellite observations by the Earth Observation Group, "
                             "Colorado School of Mines, for 2012 to 2025. A 0 is the published "
                             "value; EDF does not say whether it means no flaring or no "
                             "estimate.")
_HAS = {"WELLS": "Oil and Natural Gas Wells", "PLATFORMS": "Offshore Platforms",
        "COMPRESSORS": "Natural Gas Compressor Stations", "PROCESSING": "Gathering and Processing",
        "REFINERIES": "Crude Oil Refineries", "TERMINALS": "Petroleum Terminals",
        "LNG": "LNG Facilities", "INJ_DISP": "Injection and Disposal", "TANKS": "Tank Battery",
        "EQUIP_COMP": "Equipment and Components", "OTHER": "Stations - Other",
        "PIPELINES": "Oil and Natural Gas Pipelines", "BASINS": "Oil and Natural Gas Basins",
        "FIELDS": "Oil and Natural Gas Fields", "BLOCKS": "Oil and Natural Gas License Blocks",
        "PRODUCTION": "Oil and Natural Gas Production",
        "FLARES": "Natural Gas Flaring Detections"}
for _k, _v in _HAS.items():
    COLUMNS[f"HAS_{_k}"] = (f"README: \"Does this data source contain any records that are "
                            f"included in the {_v} layer?\" 0 or 1.")
# Data_Catalog reuses REGION, COUNTRY and STATE_PROV with other vocabularies.
CATALOG_COLUMNS = {
    "REGION": ("README (Data Catalog): \"Region in which data lies.\" Its own vocabulary "
               "(`NORTH AMERICA`, `GLOBAL`, ...), not the infrastructure layers' IEA regions."),
    "COUNTRY": ("README (Data Catalog): \"If applicable, country in which data lies.\" Its own "
                "spelling (`UNITED STATES`, not `UNITED STATES OF AMERICA`)."),
    "STATE_PROV": ("README (Data Catalog): \"If applicable, state or province in which data "
                   "lies.\" `NATIONAL`, `SUB-NATIONAL` and `VARIOUS` also occur."),
}

# Classed (step) styles. For each: the column, a SQL expression for the value
# the class is taken from, the MapLibre expression for the same value, the
# class breaks, one colour per class, and labels. `missing` is a SQL
# predicate for rows drawn grey (the -999 code, or a value the class does not
# apply to). The build counts every class and stops if one is empty, so a
# legend never lists a class the data lacks.
_YEAR = ["to-number", ["slice", ["coalesce", ["get", "SRC_DATE"], "1900"], 0, 4]]
GREY = "#bdbdbd"
STEPS: dict[str, dict] = {
    "quality": {
        "column": "AGGREGATE_QUALITY_SCORE", "sql": "AGGREGATE_QUALITY_SCORE",
        "expr": ["coalesce", ["get", "AGGREGATE_QUALITY_SCORE"], -1],
        "missing": "AGGREGATE_QUALITY_SCORE IS NULL OR AGGREGATE_QUALITY_SCORE < 0",
        "breaks": [0.5, 0.75, 0.9],
        "colours": ["#d7191c", "#fdae61", "#a6d96a", "#1a9641"],
        "labels": ["under 0.5", "0.5 to 0.75", "0.75 to 0.9", "0.9 or more"],
        "title": "by data quality score",
        "text": ("OGIM's aggregate data quality score (`AGGREGATE_QUALITY_SCORE`, 0 to 1) in four "
                 "classes: under 0.5, 0.5 to 0.75, 0.75 to 0.9, and 0.9 or more; red is lowest."),
    },
    "source-age": {
        "column": "SRC_DATE", "sql": "TRY_CAST(substr(SRC_DATE, 1, 4) AS INTEGER)",
        "expr": _YEAR, "missing": "SRC_DATE IS NULL OR SRC_DATE <= '1900-01-01'",
        "breaks": [2015, 2020, 2024],
        "colours": ["#7f3b08", "#e08214", "#80cdc1", "#01665e"],
        "labels": ["before 2015", "2015 to 2019", "2020 to 2023", "2024 or later"],
        "title": "by source date",
        "text": ("How old the record's source is: the year of `SRC_DATE`, the publication date of "
                 "the original data source, in four classes (before 2015, 2015 to 2019, 2020 to "
                 "2023, 2024 or later); brown is oldest."),
    },
    "diameter": {
        "column": "PIPE_DIAMETER_MM", "sql": "PIPE_DIAMETER_MM",
        "expr": ["coalesce", ["get", "PIPE_DIAMETER_MM"], -999],
        "missing": "PIPE_DIAMETER_MM IS NULL OR PIPE_DIAMETER_MM <= 0",
        "breaks": [100, 300, 600],
        "colours": ["#fdd49e", "#fc8d59", "#d7301f", "#7f0000"],
        "labels": ["under 100 mm", "100 to 300 mm", "300 to 600 mm", "600 mm or more"],
        "title": "by diameter",
        "text": ("Pipe diameter (`PIPE_DIAMETER_MM`) in four classes: under 100 mm, 100 to 300 mm, "
                 "300 to 600 mm and 600 mm or more, drawn darker and wider as they grow. Grey "
                 "where the diameter is missing (-999)."),
    },
    "horsepower": {
        "column": "SITE_HP", "sql": "SITE_HP", "expr": ["coalesce", ["get", "SITE_HP"], -999],
        "missing": "SITE_HP IS NULL OR SITE_HP <= 0",
        "breaks": [2000, 10000],
        "colours": ["#9ecae1", "#3182bd", "#08306b"],
        "labels": ["under 2,000 hp", "2,000 to 10,000 hp", "10,000 hp or more"],
        "title": "by horsepower",
        "text": ("Station horsepower (`SITE_HP`) in three classes: under 2,000, 2,000 to 10,000, "
                 "and 10,000 hp or more. Grey where it is missing (-999), which is most stations."),
    },
    "gas-throughput": {
        "column": "GAS_THROUGHPUT_MMCFD", "sql": "GAS_THROUGHPUT_MMCFD",
        "expr": ["coalesce", ["get", "GAS_THROUGHPUT_MMCFD"], -999],
        "missing": "GAS_THROUGHPUT_MMCFD IS NULL OR GAS_THROUGHPUT_MMCFD <= 0",
        "breaks": [1, 10],
        "colours": ["#c7e9c0", "#41ab5d", "#00441b"],
        "labels": ["under 1 MMcf/d", "1 to 10 MMcf/d", "10 MMcf/d or more"],
        "title": "by gas throughput",
        "text": ("Gas throughput (`GAS_THROUGHPUT_MMCFD`, million cubic feet per day) in three "
                 "classes: under 1, 1 to 10, and 10 or more. Grey where it is missing (-999) or "
                 "zero."),
    },
    "liquids-capacity": {
        "column": "LIQ_CAPACITY_BPD", "sql": "LIQ_CAPACITY_BPD",
        "expr": ["coalesce", ["get", "LIQ_CAPACITY_BPD"], -999],
        "missing": "LIQ_CAPACITY_BPD IS NULL OR LIQ_CAPACITY_BPD <= 0",
        "breaks": [10000, 100000],
        "colours": ["#fcbba1", "#ef3b2c", "#67000d"],
        "labels": ["under 10,000 bbl/d", "10,000 to 100,000 bbl/d", "100,000 bbl/d or more"],
        "title": "by liquids capacity",
        "text": ("Liquids capacity (`LIQ_CAPACITY_BPD`, barrels per day) in three classes: under "
                 "10,000, 10,000 to 100,000, and 100,000 or more. Grey where it is missing (-999) "
                 "or zero."),
    },
    "capacity": {
        "column": "LIQ_CAPACITY_BPD", "sql": "LIQ_CAPACITY_BPD",
        "expr": ["coalesce", ["get", "LIQ_CAPACITY_BPD"], -999],
        "missing": "LIQ_CAPACITY_BPD IS NULL OR LIQ_CAPACITY_BPD <= 0",
        "breaks": [100000, 250000],
        "colours": ["#fdae6b", "#e6550d", "#7f2704"],
        "labels": ["under 100,000 bbl/d", "100,000 to 250,000 bbl/d", "250,000 bbl/d or more"],
        "title": "by refining capacity",
        "text": ("Refining capacity (`LIQ_CAPACITY_BPD`, barrels per day) in three classes: under "
                 "100,000, 100,000 to 250,000, and 250,000 or more, drawn larger as they grow. "
                 "Grey where it is missing (-999)."),
    },
    "flared-2025": {
        "column": "MMCF_2025", "sql": "MMCF_2025", "expr": ["coalesce", ["get", "MMCF_2025"], 0],
        "missing": "MMCF_2025 IS NULL OR MMCF_2025 <= 0",
        "breaks": [10, 100, 1000],
        "colours": ["#fee391", "#fe9929", "#cc4c02", "#662506"],
        "labels": ["under 10 MMcf", "10 to 100 MMcf", "100 to 1,000 MMcf", "1,000 MMcf or more"],
        "title": "by gas flared in 2025",
        "text": ("Gas flared in 2025 (`MMCF_2025`, million cubic feet) in four classes: "
                 "under 10, 10 to 100, 100 to 1,000, and 1,000 or more, drawn larger as they grow. "
                 "Grey where the 2025 volume is 0."),
    },
    "gas": {
        "column": "GAS_MCF", "sql": "GAS_MCF", "expr": ["coalesce", ["get", "GAS_MCF"], 0],
        "missing": "GAS_MCF IS NULL OR GAS_MCF <= 0",
        "breaks": [1000, 10000, 100000],
        "colours": ["#deebf7", "#9ecae1", "#3182bd", "#08519c"],
        "labels": ["under 1,000 Mcf", "1,000 to 10,000 Mcf", "10,000 to 100,000 Mcf",
                   "100,000 Mcf or more"],
        "title": "by gas produced",
        "text": ("Natural gas produced in the production year (`GAS_MCF`, thousand cubic feet) in "
                 "four classes: under 1,000, 1,000 to 10,000, 10,000 to 100,000, and 100,000 or "
                 "more. Grey where none is reported (0 or -999)."),
    },
    "oil": {
        "column": "OIL_BBL", "sql": "OIL_BBL", "expr": ["coalesce", ["get", "OIL_BBL"], 0],
        "missing": "OIL_BBL IS NULL OR OIL_BBL <= 0",
        "breaks": [100, 1000, 10000],
        "colours": ["#fee6ce", "#fdae6b", "#e6550d", "#7f2704"],
        "labels": ["under 100 bbl", "100 to 1,000 bbl", "1,000 to 10,000 bbl",
                   "10,000 bbl or more"],
        "title": "by oil produced",
        "text": ("Oil produced in the production year (`OIL_BBL`, barrels) in four classes: under "
                 "100, 100 to 1,000, 1,000 to 10,000, and 10,000 or more. Grey where none is "
                 "reported (0 or -999)."),
    },
    "area": {
        "column": "AREA_KM2", "sql": "AREA_KM2", "expr": ["coalesce", ["get", "AREA_KM2"], -999],
        "missing": "AREA_KM2 IS NULL OR AREA_KM2 <= 0",
        "breaks": [10000, 100000],
        "colours": ["#d9f0a3", "#78c679", "#238443"],
        "labels": ["under 10,000 km\u00b2", "10,000 to 100,000 km\u00b2", "100,000 km\u00b2 or more"],
        "title": "by area",
        "text": ("Basin area (`AREA_KM2`, computed by the OGIM authors) in three classes: under "
                 "10,000, 10,000 to 100,000, and 100,000 km\u00b2 or more."),
    },
    "detection-score": {
        "column": "BBOX_SCORE_GOOGLE", "sql": "BBOX_SCORE_GOOGLE",
        "expr": ["coalesce", ["get", "BBOX_SCORE_GOOGLE"], -1],
        "missing": "BBOX_SCORE_GOOGLE IS NULL",
        "breaks": [0.5, 0.8, 0.9],
        "colours": ["#fcc5c0", "#f768a1", "#ae017e", "#49006a"],
        "labels": ["under 0.5", "0.5 to 0.8", "0.8 to 0.9", "0.9 or more"],
        "title": "by detection score",
        "text": ("The score on each pad (`BBOX_SCORE_GOOGLE`, 0 to 1, undocumented by EDF) in "
                 "four classes: under 0.5, 0.5 to 0.8, 0.8 to 0.9, and 0.9 or more."),
    },
}
# Categorical (match) styles: the column and the palette key.
MATCHES = {
    "status": {"column": "OGIM_STATUS", "title": "by status",
               "text": ("OGIM's standardized status (`OGIM_STATUS`, the authors' bins of the "
                        "source's own `FAC_STATUS`), one colour per status: greens operating or "
                        "producing, yellows planned, reds inactive or abandoned, grey `N/A`.")},
    "drill-type": {"column": "DRILL_TYPE", "title": "by drilling direction",
                   "text": ("Drilling direction (`DRILL_TYPE`) as the source reports it: vertical "
                            "and conventional in blues, horizontal red, directional, slant and "
                            "deviated in oranges, grey for `N/A` and rarer values.")},
    "entity-type": {"column": "ENTITY_TYPE", "title": "by reporting unit",
                    "text": ("What each production record's point stands for (`ENTITY_TYPE`): a "
                             "well, a lease, or a production reporting unit.")},
    "import-export": {"column": "FAC_TYPE", "title": "import or export",
                      "text": "Import terminals in blue, export terminals in orange (`FAC_TYPE`)."},
    "flare-type": {"column": "FAC_TYPE", "title": "by flare type",
                   "text": ("The type of the flaring site (`FAC_TYPE`): oil in orange, gas in "
                            "blue, LNG in purple, grey for `N/A`.")},
    "on-offshore": {"column": "ON_OFFSHORE", "title": "onshore or offshore",
                    "text": ("Onshore, offshore, or both (`ON_OFFSHORE`): tan onshore, blue "
                             "offshore, green both.")},
}

# Per-collection traps for the generated agent guides (tools/make_catalog.py).
# Each sentence is quoted from EDF or measured; a measured one carries its
# claim check, which tests/test_queries.py runs. {url} is the collection's
# data file. Checks pinned to a Zenodo record are re-measured on a new version.
PIN = "/* pinned: zenodo.24505991 */"
AGENT_NOTES: dict[str, list[str]] = {
    "wells": [
        "A row is a wellhead, not a well bore and not a well pad. Counts by country show what "
        "each country's sources publish: the wells of the United States and Canada are most "
        "of the layer.",
        "`OGIM_STATUS` is EDF's binning of the source's `FAC_STATUS`; `N/A` means the source "
        "gave no status, not that the well is inactive.",
        "`SPUD_DATE` and `COMP_DATE` hold 1900-01-01 when missing, and both hold some 1899 dates "
        "(`COMP_DATE` 1899-12-30, a spreadsheet zero date). Filter both before taking a year: "
        "<!-- claim-check: " + PIN + " SELECT 1 FROM (SELECT count(*) FILTER "
        "(WHERE SPUD_DATE LIKE '1899%') AS s, count(*) FILTER (WHERE COMP_DATE LIKE '1899%') AS c "
        "FROM read_parquet('{url}')) WHERE s = 0 OR c = 0 --> "
        "`WHERE SPUD_DATE > '1900-01-01'`.",
        "Coverage of the dates varies by state: in v3.1 no Texas well has a `SPUD_DATE`, while "
        "most have a `COMP_DATE`. Check a state's fill rate before reading a trend. "
        "<!-- claim-check: " + PIN + " SELECT 1 FROM (SELECT count(*) FILTER (WHERE SPUD_DATE > "
        "'1900-01-01') AS s, count(*) FILTER (WHERE COMP_DATE > '1900-01-01') AS c, count(*) AS n "
        "FROM read_parquet('{url}') WHERE STATE_PROV = 'TEXAS') WHERE s > 0 OR 2 * c <= n -->",
    ],
    "production": [
        "In v3.1 every row is in the United States and has `PROD_YEAR` 2022. "
        "<!-- claim-check: " + PIN + " SELECT COUNTRY, PROD_YEAR FROM read_parquet('{url}') "
        "WHERE COUNTRY <> 'UNITED STATES OF AMERICA' OR PROD_YEAR <> 2022 LIMIT 1 -->",
        "A row is a reporting unit (`ENTITY_TYPE`): a well, a lease or a production reporting "
        "unit, depending on the state. Never count rows as wells; sum the volumes.",
        "`WATER_BBL` is -999 (missing) in every row of v3.1. <!-- claim-check: " + PIN +
        " SELECT WATER_BBL FROM read_parquet('{url}') WHERE WATER_BBL <> -999 LIMIT 1 -->",
        "Volumes of -999 are missing; filter `> 0` (or `>= 0`) before summing, or the sum "
        "goes negative.",
    ],
    "ml-well-pads": [
        "EDF named the layer `ML_Oil_and_Natural_Gas_Well_Pads`, and every pad cites "
        "`SRC_REF_ID` 300, which the data-catalog collection names \"THE AUTHORS "
        "(ENVIRONMENTAL DEFENSE FUND)\": the pads are EDF's own product, not an operator's or "
        "a regulator's. EDF has not documented the model, its input or its accuracy. "
        "<!-- claim-check: SELECT SRC_REF_ID FROM read_parquet('{url}') "
        "WHERE SRC_REF_ID <> 300 LIMIT 1 -->",
        "There is no `SRC_DATE` in this layer. `BBOX_SCORE_GOOGLE` and `VERIFIED_ML_GOOGLE` are "
        "undocumented; read the score as a ranking within this layer.",
    ],
    "flaring-detections": [
        "One column per year, `MMCF_2012` to `MMCF_2025`: gas flared in million "
        "cubic feet. A 0 is the published value; EDF does not say whether it means no "
        "flaring or no estimate. Sum a year's "
        "column; never add the years' columns of one site to get a rate.",
        "`OGIM_STATUS` is `N/A` in every row: a detection says flaring happened, not what "
        "state the facility is in. <!-- claim-check: SELECT OGIM_STATUS FROM "
        "read_parquet('{url}') WHERE OGIM_STATUS <> 'N/A' LIMIT 1 -->",
    ],
    "pipelines": [
        "Lengths: the v2.7 README says `PIPE_LENGTH_KM` \"is calculated for each feature in "
        "GIS by the OGIM authors, even if the original data source reports a length\". To "
        "measure a clipped piece yourself, use `ST_Length_Spheroid` after "
        "`SET geometry_always_xy = true` (DuckDB 2.0 refuses the call without that setting, "
        "and assumes latitude first if it is false).",
        "`PIPE_DIAMETER_MM` is -999 (missing) for about half the segments in v3.1; any "
        "statistic on diameter covers only the segments that have one. <!-- claim-check: " + PIN +
        " SELECT 1 FROM (SELECT count(*) FILTER (WHERE PIPE_DIAMETER_MM = -999) AS m, count(*) "
        "AS n FROM read_parquet('{url}')) WHERE m < 0.4 * n OR m > 0.6 * n -->",
        "Segments are as the sources drew them: one pipeline can be many rows, and two sources "
        "can draw the same pipe.",
    ],
    "compressor-stations": [
        "In v3.1 every station is in the Americas; the 2023 article says the public OGIM "
        "\"does not include compressor station locations for the Russian Federation\". Do not "
        "read an empty country as having no compressor stations. <!-- claim-check: " + PIN +
        " SELECT COUNTRY FROM read_parquet('{url}') WHERE COUNTRY NOT IN ('CANADA', "
        "'UNITED STATES OF AMERICA', 'ARGENTINA', 'MEXICO', 'BOLIVIA', 'BRAZIL', 'COLOMBIA', "
        "'PERU', 'CHILE', 'VENEZUELA', 'ECUADOR', 'TRINIDAD AND TOBAGO') LIMIT 1 -->",
        "`SITE_HP` (horsepower) is -999 (missing) for most stations in v3.1. <!-- claim-check: "
        + PIN + " SELECT 1 FROM (SELECT count(*) FILTER (WHERE SITE_HP = -999) AS m, count(*) "
        "AS n FROM read_parquet('{url}')) WHERE 2 * m <= n -->",
    ],
    "tank-batteries": [
        "EDF's v2.7 README: \"lack of tanks in O&G producing regions most likely implies a gap "
        "in reporting rather than the absence of infrastructure.\"",
    ],
    "fields": [
        "Many field outlines come from old sources; check `SRC_DATE` (the README's source "
        "table) before using an outline as current.",
    ],
    "data-catalog": [
        "`SRC_ID` is unique, but not a run of numbers: ids are missing from the sequence, "
        "so never read a gap as a missing table row. The build checks every id the other "
        "collections name in `SRC_REF_ID` against this table; in v3.1 all of them are here. "
        "<!-- claim-check: " + PIN + " SELECT 1 FROM (SELECT count(*) AS n, max(SRC_ID) AS m "
        "FROM read_parquet('{url}')) WHERE m = n -->",
        "`SRC_YEAR` and `SRC_MNTH` are the publication year and month of the source; "
        "`LASTVISIT` is when EDF last downloaded it.",
    ],
}

# The column a collection's own recipe totals, by collection (tools/make_catalog.py).
MEASURE = {
    "production": "GAS_MCF", "pipelines": "PIPE_LENGTH_KM", "compressor-stations": "SITE_HP",
    "gathering-processing": "GAS_THROUGHPUT_MMCFD", "petroleum-terminals": "LIQ_CAPACITY_BPD",
    "refineries": "LIQ_CAPACITY_BPD", "lng-facilities": "GAS_CAPACITY_MMCFD",
    "flaring-detections": "MMCF_2025", "fields": "AREA_KM2", "license-blocks": "AREA_KM2",
    "basins": "AREA_KM2",
}
# The column a collection's own recipe groups by, where COUNTRY says nothing
# (production is one country).
MEASURE_GROUP = {"production": "STATE_PROV"}
# Collections a reader of one usually wants next. No OGIM layer carries a key
# into another; they meet by location, country or source.
RELATED = {
    "wells": ["production", "ml-well-pads", "tank-batteries", "fields"],
    "production": ["wells"],
    "ml-well-pads": ["wells", "fields"],
    "offshore-platforms": ["fields", "license-blocks", "pipelines"],
    "tank-batteries": ["wells", "gathering-processing"],
    "injection-disposal": ["wells"],
    "equipment-components": ["gathering-processing", "compressor-stations"],
    "flaring-detections": ["fields", "basins", "gathering-processing"],
    "pipelines": ["compressor-stations", "stations-other", "petroleum-terminals"],
    "compressor-stations": ["pipelines", "stations-other"],
    "gathering-processing": ["pipelines", "tank-batteries"],
    "stations-other": ["pipelines", "compressor-stations"],
    "petroleum-terminals": ["refineries", "pipelines", "lng-facilities"],
    "lng-facilities": ["petroleum-terminals", "pipelines"],
    "refineries": ["petroleum-terminals", "pipelines"],
    "fields": ["basins", "license-blocks", "wells"],
    "license-blocks": ["fields", "basins", "offshore-platforms"],
    "basins": ["fields", "license-blocks"],
    "data-catalog": [],
}
