from pathlib import Path
from typing import Any, Dict, Iterable, Set

import pandas
from greenroad.cli import etl
from greenroad.cli.etl.dims import (
    CategoryDim,
    CatSizeDim,
    EngineTechDim,
    FuelDim,
    PollutantDim,
    TechnologyDim,
    TrafficModeDim,
    UnitDim,
)
from greenroad.cli.etl.facts import HotEmissionParamFact
from greenroad.cli.etl.load_history import LoadHistory
from greenroad.core import utils
from greenroad.core.model import (
    Categories,
    CategorySizes,
    CompatibleFuelMap,
    EngineTechnologies,
    EuroStandards,
    FuelMap,
    FuelTypes,
    Pollutants,
    TrafficModes,
    Units,
)
from loguru import logger
from pygrametl import ConnectionWrapper
from pygrametl.datasources import PandasSource


class ValueLogger:
    def __init__(self) -> None:
        self.__logger = logger
        self.__msg_cache: Set[str] = set()

    def warning(self, msg: str, *args):
        msg %= args
        if msg in self.__msg_cache:
            return
        self.__logger.warning(msg)
        self.__msg_cache.add(msg)


def __truncate(cw: ConnectionWrapper, batch: int) -> None:
    query = """
delete from public.fact_hot_emission_params
where batch_no = %s;

select setval('fact_hot_emission_params_hep_no_seq', coalesce(max(hep_no) + 1, 1), false) 
from public.fact_hot_emission_params;
"""
    cw.execute(query, [batch])


def __extract(path: Path) -> Iterable[Dict[str, Any]]:
    df = pandas.read_excel(path, sheet_name="HOT_EMISSIONS_PARAMETERS")
    utils.lower_df_columns(df)
    return PandasSource(df)


def __transform_category(row: Dict[str, Any], col: str, logger: ValueLogger) -> None:
    val = etl.to_case_insensitive_string(row[col]) or "unknown"

    try:
        category = Categories(val)
    except Exception:
        category = Categories.UNKNOWN
        logger.warning("Unknown category: {}", val)

    row[col] = category.value


def __transform_fuel(row: Dict[str, Any], col: str, logger: ValueLogger) -> None:
    val = etl.to_case_insensitive_string(row[col])
    if val is None:
        fuel = FuelTypes.UNKNOWN
        compatible_fuel = FuelTypes.UNKNOWN
    else:
        fuel = FuelMap.get(val)
        compatible_fuel = CompatibleFuelMap.get(val)

    if fuel == FuelTypes.UNKNOWN:
        logger.warning("Unknown fuel type: {}", val)

    row[col] = fuel.value.name
    row["compatible_fuel"] = compatible_fuel.value.name


def __transform_segment(row: Dict[str, Any], col: str, logger: ValueLogger) -> None:
    val = etl.to_case_insensitive_string(row[col]) or "unknown"
    try:
        size = CategorySizes(val)
    except Exception:
        size = CategorySizes.UNKNOWN
        logger.warning("Unknown category size: {}", val)

    row[col] = size.value


def __transform_euro_standard(row: Dict[str, Any], col: str, logger: ValueLogger):
    val = etl.to_case_insensitive_string(row[col]) or "unknown"
    try:
        standard = EuroStandards(val)
    except Exception:
        standard = EuroStandards.UNKNOWN
        logger.warning("Unknown euro standard: {}", val)

    row[col] = standard.value


def __transform_engine_tech(row: Dict[str, Any], col: str, logger: ValueLogger):
    val = row[col]
    if pandas.isna(val):
        row[col] = EngineTechnologies.UNKNOWN.value
        return

    val = etl.to_case_insensitive_string(row[col])

    if val is None:
        row[col] = EngineTechnologies.UNKNOWN.value
        return

    try:
        tech = EngineTechnologies(val)
    except Exception:
        tech = EngineTechnologies.UNKNOWN
        logger.warning("Unknown engine technology: {}", val)

    row[col] = tech.value


def __add_unit(row: Dict[str, Any], col: str):
    val = etl.to_case_sensitive_string(row[col]) or "unknown"
    _map = {
        Pollutants.SPN23: Units.PARTS_PER_KILOMETER,
        "SPN23 [#/kWh]": Units.PARTS_PER_KILO_WATTHOUR,
        "PM Exhaust [g/kWh]": Units.GRAM_PER_KILO_WATTHOUR,
        "EC": Units.MEGA_JOULE_PER_KILOMETER,
    }
    unit = Units.UNKNOWN if val is None else _map.get(val)

    if unit is None:
        unit = Units.GRAM_PER_KILOMETER
        logger.debug("Using default unit {}, for pollutant {}", unit.value, val)

    row["pollutant_unit"] = unit.value


def __transform_pollutant(row: Dict[str, Any], col: str, logger: ValueLogger) -> None:
    val = etl.to_case_sensitive_string(row[col]) or "unknown"
    __add_unit(row, col)

    try:
        pollutant = Pollutants(val)
    except Exception:
        pollutant = Pollutants.UNKNOWN
        logger.warning("Unknown pollutant: {}", val)

    row[col] = pollutant.value


def __transform_traffic_mode(row: Dict[str, Any], col: str, logger: ValueLogger):
    val = row[col]
    if pandas.isna(val):
        row[col] = TrafficModes.UNKNOWN.value
        return

    val = etl.to_case_insensitive_string(val)

    if val is None:
        row[col] = TrafficModes.UNKNOWN.value
        return

    try:
        mode = TrafficModes(val)
    except Exception:
        mode = TrafficModes.UNKNOWN
        logger.warning("Unknown traffic mode: {}", val)

    row[col] = mode.value


def __transform_measures(row: Dict[str, Any]) -> None:
    if pandas.isna(row["road slope"]):
        row["road slope"] = None
    if pandas.isna(row["load"]):
        row["load"] = None


def __transform(rows: Iterable[Dict[str, Any]]) -> Iterable[Dict[str, Any]]:
    logger = ValueLogger()

    for row in rows:
        __transform_category(row, "category", logger)
        __transform_fuel(row, "fuel", logger)
        __transform_segment(row, "segment", logger)
        __transform_euro_standard(row, "euro standard", logger)
        __transform_engine_tech(row, "technology", logger)
        __transform_pollutant(row, "pollutant", logger)
        __transform_traffic_mode(row, "mode", logger)
        __transform_measures(row)

        yield row


def __load(rows: Iterable[Dict[str, Any]], batch: int):
    category_dim = CategoryDim()
    category_size_dim = CatSizeDim()
    fuel_dim = FuelDim()
    pollutant_dim = PollutantDim()
    unit_dim = UnitDim()
    tech_dim = TechnologyDim()
    eng_tech_dim = EngineTechDim()
    traffic_mode_dim = TrafficModeDim()

    fact = HotEmissionParamFact()

    for row in rows:
        row["batch_no"] = batch
        row["category_no"] = category_dim.lookup(
            row,
            namemapping={
                "category_name": "category",
            },
        )

        row["cat_size_no"] = category_size_dim.lookup(
            row, namemapping={"size_name": "segment"}
        )

        row["fuel_no"] = fuel_dim.lookup(row, namemapping={"fuel_name": "fuel"})

        row["compatible_fuel_no"] = fuel_dim.lookup(
            row,
            namemapping={
                "fuel_name": "compatible_fuel",
                "fuel_no": "compatible_fuel_no",
            },
        )

        row["pollutant_no"] = pollutant_dim.lookup(
            row, namemapping={"pollutant_name": "pollutant"}
        )

        row["unit_no"] = unit_dim.lookup(
            row, namemapping={"unit_name": "pollutant_unit"}
        )

        row["tech_no"] = tech_dim.lookup(
            row, namemapping={"tech_name": "euro standard"}
        )

        row["eng_tech_no"] = eng_tech_dim.lookup(
            row, namemapping={"eng_tech": "technology"}
        )

        row["traffic_mode_no"] = traffic_mode_dim.lookup(
            row, namemapping={"traffic_mode": "mode"}
        )

        fact.insert(
            row,
            namemapping={
                "road_slope": "road slope",
                "min_speed": "min speed [km/h]",
                "max_speed": "max speed [km/h]",
                "reduction_factor": "reduction factor [%]",
                "bio_reduction_factor": "bio reduction factor [%]",
                "zeta": "zita",
                "eta": "hta",
                "value": "ef [g/km] or ecf [mj/km] or #/km or #/kwh or g/kwh",
            },
        )


def process(path: Path, cw: ConnectionWrapper, force: bool):
    load_history = LoadHistory(cw)
    load_history.ensure_schema()
    if batch_id := load_history.register(path, force):
        logger.info("Extracting...")
        rows = __extract(path)

        logger.info("Transforming and loading...")
        rows = __transform(rows)
        __truncate(cw, batch_id)
        __load(rows, batch_id)
        cw.commit()
    else:
        logger.info("{} already loaded", path)
