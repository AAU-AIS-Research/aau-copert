import itertools
from functools import lru_cache
from pathlib import Path

import sqlalchemy
from greenroad.core import utils
from greenroad.core.datasources import (
    CSVCH4ColdParamSource,
    CSVColdParamSource,
    MilageCorrectionCSVSource,
    PostgresHotEmissionParamSource,
)
from greenroad.core.model import FuelEnergyContent
from greenroad.core.repositories import Tier3ProfileRepo
from greenroad.core.services import (
    ColdEmissionParamDb,
    ColdMilageCorrectionDb,
    HotEmissionParamDb,
)
from sqlalchemy.engine import Engine
from typer import Context


@lru_cache
def get_db_engine(ctx: Context) -> Engine:
    url = utils.get_db_url(ctx.obj.get("config"))
    return sqlalchemy.create_engine(url)


def get_tier3_profil_repo(ctx: Context) -> Tier3ProfileRepo:
    engine = get_db_engine(ctx)
    return Tier3ProfileRepo(engine)


@lru_cache()
def get_hot_param_db(ctx: Context) -> HotEmissionParamDb:
    engine = get_db_engine(ctx)
    with engine.connect() as connection:
        hot_params = iter(PostgresHotEmissionParamSource(connection))
        return HotEmissionParamDb(hot_params)


@lru_cache()
def get_milage_correction_db() -> ColdMilageCorrectionDb:
    co_path = (
        Path(__file__).parents[4].joinpath("data", "co_milage_correction_factor.csv")
    )
    nox_path = (
        Path(__file__).parents[4].joinpath("data", "nox_milage_correction_factor.csv")
    )
    voc_path = (
        Path(__file__).parents[4].joinpath("data", "voc_milage_correction_factor.csv")
    )
    ec_path = (
        Path(__file__).parents[4].joinpath("data", "ec_milage_correction_factor.csv")
    )

    with (
        co_path.open() as co_file,
        nox_path.open() as nox_file,
        voc_path.open() as voc_file,
        ec_path.open() as ec_file,
    ):
        co = iter(MilageCorrectionCSVSource(co_file))
        nox = iter(MilageCorrectionCSVSource(nox_file))
        voc = iter(MilageCorrectionCSVSource(voc_file))
        ec = iter(MilageCorrectionCSVSource(ec_file))
        params = itertools.chain(co, nox, voc, ec)

        return ColdMilageCorrectionDb(params)


@lru_cache()
def get_cold_param_db() -> ColdEmissionParamDb:
    # TODO: Make cold emission parameter filepath configurable
    co_path = Path(__file__).parents[4].joinpath("data", "co_cold_parameters.csv")
    nox_path = Path(__file__).parents[4].joinpath("data", "nox_cold_parameters.csv")
    voc_path = Path(__file__).parents[4].joinpath("data", "voc_cold_parameters.csv")
    ec_path = Path(__file__).parents[4].joinpath("data", "ec_cold_parameters.csv")
    ch4_path = Path(__file__).parents[4].joinpath("data", "ch4_cold_parameters.csv")

    with (
        co_path.open() as co_file,
        nox_path.open() as nox_file,
        voc_path.open() as voc_file,
        ec_path.open() as ec_file,
        ch4_path.open() as ch4_file,
    ):
        co = iter(CSVColdParamSource(co_file))
        nox = iter(CSVColdParamSource(nox_file))
        voc = iter(CSVColdParamSource(voc_file))
        ec = iter(CSVColdParamSource(ec_file))
        ch4 = iter(CSVCH4ColdParamSource(ch4_file))
        params = itertools.chain(co, nox, voc, ec, ch4)

        return ColdEmissionParamDb(params)


@lru_cache
def get_fuel_energy_content() -> FuelEnergyContent:
    return FuelEnergyContent()
