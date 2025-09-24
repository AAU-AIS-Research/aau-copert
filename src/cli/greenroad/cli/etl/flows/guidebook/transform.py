from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Iterable

from greenroad.cli import etl
from greenroad.core.model import Categories, CategorySizes, EuroStandards, FuelTypes
from loguru import logger
from pygrametl.datasources import TypedCSVSource

# Ranges
EURO_1_AND_LATER = "euro 1 and later"
EURO_2_AND_LATER = "euro 2 and later"
EURO_3_AND_LATER = "euro 3 and later"
EURO_4_AND_LATER = "euro 4 and later"
EURO_6_EC_715_2007 = "euro 6 - ec 715/2007"
EURO_I_AND_LATER = "euro i and later"
PRE_ECE_TO_OPEN_LOOP = "pre-ece to open loop"


def value_cast(val: str):
    val = val.lower().strip()

    if val == "na":
        return None

    try:
        return float(val)
    except:
        # TODO: Log a warning
        return None


def get_mappings() -> dict[str, Callable]:
    return {"Value": value_cast, "CI_lower": value_cast, "CI_upper": value_cast}


def transform_technology(row: dict[Any, Any | None]) -> None:
    col = "Technology"
    tech = etl.to_case_insensitive_string(row[col])
    category = Categories.UNKNOWN

    # TODO: Generelly, technology column is a mess. Find out which terms overlaps e.g. LGV can be both Large Goods Vehicle and Light Goods Vehicle.
    if tech is None or tech == "na":
        # Explicit unknown category
        pass
    elif tech.startswith("passenger car"):
        category = Categories.PASSENGER_CAR
    elif tech.startswith("hgvs"):
        category = Categories.HEAVY_GOODS_VEHICLE
    elif tech.startswith("light commercial vehicle"):
        category = Categories.LIGHT_COMMERCIAL_VEHICLE
    elif tech.startswith("heavy-duty vehicle") or tech.startswith("heavy-duty truck"):
        category = Categories.HEAVY_DUTY_VEHICLE
    elif tech.startswith("all vehicle"):
        category = Categories.ALL_VEHICLE
    elif tech.startswith("l-category") or tech == "mopeds and motorcycles":
        category = Categories.L_CATEGORY
    elif tech == "buses":
        category = Categories.BUS

    row[col] = category.value


def transform_fuel(row: dict[str, Any]) -> None:
    column = "Fuel"
    fuel: str | None = etl.to_case_insensitive_string(row[column])

    fuel_type = None
    if not fuel:
        fuel_type = FuelTypes.UNKNOWN
    elif fuel.startswith("e5"):
        fuel_type = FuelTypes.E5
    elif fuel.startswith("e10"):
        fuel_type = FuelTypes.E10
    elif fuel.startswith("cng"):
        fuel_type = FuelTypes.CNG
    elif fuel.startswith("e85"):
        fuel_type = FuelTypes.E85
    elif fuel.startswith("lpg"):
        fuel_type = FuelTypes.LPG
    elif fuel == "lng":
        fuel_type = FuelTypes.LNG
    elif fuel.startswith("gasoline") or fuel.startswith("petrol"):
        fuel_type = FuelTypes.PETROL
    elif fuel == "diesel":
        fuel_type = FuelTypes.DIESEL
    else:
        fuel_type = FuelTypes.UNKNOWN
        logger.debug("Unknown fuel type: {}", fuel)

    # Fix issues in the csv file
    if row["table_name"] == "3-27":
        if row["table_row"] == 25:
            fuel_type = FuelTypes.PETROL
        elif row["table_row"] == 26:
            fuel_type = FuelTypes.DIESEL
    if row["table_name"] == "3-20" and row["table_row"] in range(10, 19):
        fuel_type = FuelTypes.DIESEL

    row[column] = fuel_type.value.name


def transform_sector(row: dict[Any, str]):
    key = "Sector"
    sector = etl.to_case_insensitive_string(row[key])

    if sector is None:
        sector = "unknown"
    elif sector.startswith("road transport"):
        sector = "road transport"

    row[key] = sector


def transform_type(row: dict[str, Any]) -> None:
    col = "Type"
    type_name = etl.to_case_insensitive_string(row[col])

    if type_name is None:
        raise Exception("Type must be set")

    _, tier, type_name = type_name.split(" ", 2)
    row["tier"] = int(tier)
    row["type_name"] = type_name


def transform_table(row: dict[str, Any]):
    col = "Table"
    table = etl.to_case_insensitive_string(row[col])

    if table is None:
        row["table_name"] = "unknown"
        row["table_row"] = None
        return

    sections = table.removeprefix("table_").rsplit("_", 1)

    if len(sections) == 1:
        table_name = sections[0]
        row_number = None
    elif sections[1].isnumeric():
        table_name = sections[0]
        row_number = int(sections[1])
    else:
        table_name = sections[0] + sections[1]
        row_number = None

    row["table_name"] = table_name
    row["table_row"] = row_number


def transform_pollutant(row: dict[str, Any]):
    name_col = "Pollutant"
    dsc_col = "pollutant_dsc"
    pollutant_name = etl.to_case_sensitive_string(row.get(name_col))

    if pollutant_name is None:
        pollutant_name = "unknown"
    elif pollutant_name in {"Energy Consumption", "Fuel consumption"}:
        pollutant_name = pollutant_name.lower()

    row[name_col] = pollutant_name
    row[dsc_col] = None


def transform_reference(row: dict[Any, str]) -> None:
    col = "Reference"
    ref_name = etl.to_case_sensitive_string(row[col])

    if ref_name is None:
        ref_name = "unknown"

    row[col] = ref_name


def transform_unit(row: dict[str, Any]) -> None:
    col = "Unit"
    row[col] = etl.to_case_sensitive_string(row.get(col, None)) or "unknown"


def transform_pollutant_source(row: dict[str, Any]) -> None:
    col = "Pollutant_src"

    if (
        row["table_name"] in {"3-17", "3-19", "3-21", "3-23", "3-25"}
        and row["Pollutant"] == "CO2"
    ):
        row[col] = "lubricant oil"
        return

    source = row.get(col, "fuel")
    row[col] = etl.to_case_insensitive_string(source)


def transform_abatement(row: dict[str, Any]):
    default = "unknown"
    abatement = etl.to_case_insensitive_string(row["Abatement"])

    if abatement is None:
        row["tech_name"] = default
        row["size_name"] = default
        return

    def get_size(default: CategorySizes = CategorySizes.UNKNOWN) -> CategorySizes:
        # This is a dirty hack necessary as it is impossible to distingish
        # between the following cases due to data formatting error from EFDB
        if row["Sector"] == "road transport" and row["table_name"] in {"3-25", "3-26"}:
            if row["table_row"] in range(1, 5):
                return CategorySizes.MOPED_2_STROKE_LT_50
            elif row["table_row"] in range(5, 9):
                return CategorySizes.MOPED_4_STROKE_LT_50
            elif row["table_row"] in range(13, 17):
                return CategorySizes.MOTORCYCLE_4_STROKE_LT_250

        if row["Sector"] == "road transport" and row["table_name"] == "3-27":
            if row["table_row"] in range(42, 46):
                return CategorySizes.MOPED_2_STROKE_LT_50
            elif row["table_row"] in range(46, 50):
                return CategorySizes.MOPED_4_STROKE_LT_50
            elif row["table_row"] in range(54, 56):
                return CategorySizes.MOTORCYCLE_4_STROKE_LT_250

        if abatement is None:
            return default

        sizes = {
            "mini-cars": CategorySizes.MICRO_CAR,
            "mini cars": CategorySizes.MICRO_CAR,
            "atv": CategorySizes.ATV,
            "mini": CategorySizes.MINI,
            "small": CategorySizes.SMALL,
            "medium": CategorySizes.MEDIUM,
            "large-suv-executive": CategorySizes.LARGE_SUV_EXECUTIVE,
            "hybrid petrol large": CategorySizes.LARGE_SUV_EXECUTIVE,
            ">3.5 t": CategorySizes.GT_3_5,
            "> 3.5 t": CategorySizes.GT_3_5,
            "<=7.5 t": CategorySizes.HDV_LTE_7_5,
            "7.5 - 16 t": CategorySizes.HDV_BETWEEN_7_5_AND_16,
            "7.5-16 t": CategorySizes.HDV_BETWEEN_7_5_AND_16,
            "16 - 32 t": CategorySizes.HDV_BETWEEN_16_AND_32,
            "16-32 t": CategorySizes.HDV_BETWEEN_16_AND_32,
            ">32 t": CategorySizes.HDV_GT_32,
            "> 32 t": CategorySizes.HDV_GT_32,
            "urban cng buses": CategorySizes.BUS_URBAN,
            "urban buses standard": CategorySizes.BUS_URBAN,
            "urban buses, standard": CategorySizes.BUS_URBAN,
            "coaches standard": CategorySizes.BUS_COACH,
            "coaches, standard": CategorySizes.BUS_COACH,
            "2-stroke >50 cm³": CategorySizes.MOTORCYCLE_2_STROKE_GT_50,
            "2-stroke > 50 cm³": CategorySizes.MOTORCYCLE_2_STROKE_GT_50,
            "4-stroke 250 - 750 cm³": CategorySizes.MOTORCYCLE_4_STROKE_BETWEEN_250_AND_750,
            "4-stroke 250-750 cm³": CategorySizes.MOTORCYCLE_4_STROKE_BETWEEN_250_AND_750,
            "4-stroke >750 cm³": CategorySizes.MOTORCYCLE_4_STROKE_GT_750,
            "4-stroke > 750 cm³": CategorySizes.MOTORCYCLE_4_STROKE_GT_750,
            "2-stroke": CategorySizes.TWO_STROKE,
        }

        return next(
            (value for size, value in sizes.items() if size in abatement), default
        )

    def get_euro_norm() -> str:
        if abatement is None:
            return EuroStandards.UNKNOWN.value

        norm_map = {
            "hd euro iii": EuroStandards.EURO_III.value,
            "hd euro ii": EuroStandards.EURO_II.value,
            "hd euro i": EuroStandards.EURO_I.value,
            "euro 1 - 91/441/eec": EuroStandards.EURO_1.value,
            "euro 1 - 93/59/eec": EuroStandards.EURO_1.value,
            "euro i - 91/542/eec i": EuroStandards.EURO_I.value,
            "euro 1 and on": EURO_1_AND_LATER,
            "euro 1 and later": EURO_1_AND_LATER,
            "euro i and later": EURO_I_AND_LATER,
            "euro 1": EuroStandards.EURO_1.value,
            "euro 2 - 94/12/eec": EuroStandards.EURO_2.value,
            "euro 2 - 96/69/eec": EuroStandards.EURO_2.value,
            "euro 2 and on": EURO_2_AND_LATER,
            "euro 2": EuroStandards.EURO_2.value,
            "euro ii - 91/542/eec ii": EuroStandards.EURO_II.value,
            "euro 3 - 98/69/ec i": EuroStandards.EURO_3.value,
            "euro iii - 2000": EuroStandards.EURO_III.value,
            "euro 3 and on": EURO_3_AND_LATER,
            "euro 3": EuroStandards.EURO_3.value,
            "euro 4 - 98/69/ec ii": EuroStandards.EURO_4.value,
            "euro 4 and later": EURO_4_AND_LATER,
            "euro 4": EuroStandards.EURO_4.value,
            "euro iv - 2005": EuroStandards.EURO_IV.value,
            "euro 5 - ec 715/2007": EuroStandards.EURO_5.value,
            "euro 5": EuroStandards.EURO_5.value,
            "euro v - 2008": EuroStandards.EURO_V.value,
            "euro vi": EuroStandards.EURO_VI.value,
            "euro 6 up to 2016": EuroStandards.EURO_6_ABC.value,
            "euro 6 up to 2017": EuroStandards.EURO_6_ABC.value,
            "euro 6 2017-2019": EuroStandards.EURO_6_D_TMP.value,
            "euro 6 2018-2020": EuroStandards.EURO_6_D_TMP.value,
            "euro 6 2020+": EuroStandards.EURO_6_D.value,
            "euro 6 2021+": EuroStandards.EURO_6_D.value,
            "euro 6 - ec 715/2007": EURO_6_EC_715_2007,
            "pre ece": EuroStandards.PRE_ECE.value,
            "ece 15/00-01": EuroStandards.ECE_1500.value,
            "ece 15/02": EuroStandards.ECE_1502.value,
            "ece 15/03": EuroStandards.ECE_1503.value,
            "ece 15/04": EuroStandards.ECE_1504.value,
            "eev": EuroStandards.EEV.value,
            "pre-ece to open loop": PRE_ECE_TO_OPEN_LOOP,
            "open loop": EuroStandards.OPEN_LOOP.value,
            "conventional": EuroStandards.CONVENTIONAL.value,
        }

        return next(
            (value for norm, value in norm_map.items() if norm in abatement), default
        )

    if "hybrid" in abatement:
        row["Fuel"] = f"{row['Fuel']} hybrid"
    if "phev" in abatement:
        row["Fuel"] = f"{row['Fuel']} phev"

    row["tech_name"] = get_euro_norm()
    row["size_name"] = get_size().value

    # Fixing error in csv file where diesel has bin confused with gasoline
    if row["size_name"] == "mini-car":
        row["Fuel"] = "diesel"

    # Fix inconsistency between table 3-17 and 3-18
    if row["table_name"] == "3-18" and row["table_row"] in range(76, 81):
        row["tech_name"] = EURO_4_AND_LATER
    # Fix error in csv file where "and later" is missing
    elif row["table_name"] == "3-27" and row["table_row"] in range(16, 19):
        row["tech_name"] = EURO_4_AND_LATER


def expand(row: dict[Any, str]) -> list[dict[Any, str]]:
    expansion = None
    if row["Technology"] in {"passenger car", "light commercial vehicle"}:
        if row["tech_name"] == EURO_1_AND_LATER:
            expansion = [
                EuroStandards.EURO_1,
                EuroStandards.EURO_2,
                EuroStandards.EURO_3,
                EuroStandards.EURO_4,
                EuroStandards.EURO_5,
                EuroStandards.EURO_6_ABC,
                EuroStandards.EURO_6_D_TMP,
                EuroStandards.EURO_6_D,
            ]
        elif row["tech_name"] == EURO_4_AND_LATER:
            expansion = [
                EuroStandards.EURO_4,
                EuroStandards.EURO_5,
                EuroStandards.EURO_6_ABC,
                EuroStandards.EURO_6_D_TMP,
                EuroStandards.EURO_6_D,
            ]
        elif row["tech_name"] == PRE_ECE_TO_OPEN_LOOP:
            expansion = [
                EuroStandards.PRE_ECE,
                EuroStandards.ECE_1500,
                EuroStandards.ECE_1502,
                EuroStandards.ECE_1503,
                EuroStandards.ECE_1504,
            ]
            # "pre-ece to open loop" can mean both "open loop" inclusive
            if row["size_name"] is not CategorySizes.LARGE_SUV_EXECUTIVE.value:
                expansion.append(EuroStandards.OPEN_LOOP)

        elif row["tech_name"] == EURO_6_EC_715_2007:
            expansion = [
                EuroStandards.EURO_6_ABC,
                EuroStandards.EURO_6_D_TMP,
                EuroStandards.EURO_6_D,
            ]
    elif row["Technology"] in {"heavy-duty vehicle", "bus"}:
        if row["tech_name"] == EURO_I_AND_LATER:
            expansion = [
                EuroStandards.EURO_I,
                EuroStandards.EURO_II,
                EuroStandards.EURO_III,
                EuroStandards.EURO_IV,
                EuroStandards.EURO_V,
                EuroStandards.EURO_VI,
            ]
    elif row["Technology"] == "l-category":
        if row["tech_name"] == EURO_1_AND_LATER:
            expansion = [
                EuroStandards.EURO_1,
                EuroStandards.EURO_2,
                EuroStandards.EURO_3,
                EuroStandards.EURO_4,
                EuroStandards.EURO_5,
            ]
        elif row["tech_name"] == EURO_2_AND_LATER:
            expansion = [
                EuroStandards.EURO_2,
                EuroStandards.EURO_3,
                EuroStandards.EURO_4,
                EuroStandards.EURO_5,
            ]
        elif row["tech_name"] == EURO_3_AND_LATER:
            expansion = [
                EuroStandards.EURO_3,
                EuroStandards.EURO_4,
                EuroStandards.EURO_5,
            ]

    if expansion is None:
        return [row]

    rv = []
    for euro_norm in expansion:
        row_copy = row.copy()
        row_copy["tech_name"] = euro_norm.value
        rv.append(row_copy)
    return rv


def transform(filepath: Path) -> Iterable[dict[str, Any]]:
    with open(filepath, "r", encoding="utf-8-sig", errors="strict") as f:
        source = TypedCSVSource(f, casts=get_mappings(), delimiter=",")

        for row in source:
            transform_table(row)
            transform_fuel(row)
            transform_sector(row)
            transform_technology(row)
            transform_type(row)
            transform_pollutant(row)
            transform_reference(row)
            transform_unit(row)

            # Requires transform_table()
            transform_pollutant_source(row)

            # Requires transform_fuel()
            # Requires transform_sector()
            transform_abatement(row)

            yield from expand(row)
