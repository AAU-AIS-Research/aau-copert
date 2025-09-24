import itertools
from functools import lru_cache

import sqlalchemy
from greenroad.core import data, utils
from greenroad.core.datasources import (
    CSVCH4ColdParamSource,
    CSVColdParamSource,
    MilageCorrectionCSVSource,
    PostgresHotEmissionParamSource,
)
from greenroad.core.model import GreenRoadConfig
from greenroad.core.repositories import (
    ProfileRepo,
    RoadMapRepo,
    RoutingRepo,
    SegmentRepo,
    Tier1ProfileRepo,
    Tier2ProfileRepo,
    Tier3ProfileRepo,
)
from greenroad.core.services import (
    ColdEmissionParamDb,
    ColdMilageCorrectionDb,
    HotEmissionParamDb,
)
from hashids import Hashids
from sqlalchemy.engine import Engine


@lru_cache()
def get_config() -> GreenRoadConfig:
    return utils.get_configs()


@lru_cache()
def get_sql_engine() -> Engine:
    configs = get_config()
    url = utils.get_db_url(configs)
    return sqlalchemy.create_engine(url, pool_size=10, paramstyle="pyformat")


@lru_cache()
def get_hashids() -> Hashids:
    config = get_config()
    return Hashids(salt=config.api.hashIdSalt)


@lru_cache()
def get_road_map_repo() -> RoadMapRepo:
    engine = get_sql_engine()
    return RoadMapRepo(engine)


@lru_cache()
def get_routing_repo() -> RoutingRepo:
    engine = get_sql_engine()
    road_map = get_road_map_repo()
    hashids = get_hashids()
    return RoutingRepo(engine, road_map, hashids)


@lru_cache()
def get_profile_repo() -> ProfileRepo:
    engine = get_sql_engine()
    return ProfileRepo(engine)


@lru_cache()
def get_segment_repo() -> SegmentRepo:
    engine = get_sql_engine()
    road_map = get_road_map_repo()
    return SegmentRepo(engine, road_map)


@lru_cache()
def get_tier1_profile_repo() -> Tier1ProfileRepo:
    engine = get_sql_engine()
    return Tier1ProfileRepo(engine)


@lru_cache()
def get_tier2_profile_repo() -> Tier2ProfileRepo:
    engine = get_sql_engine()
    return Tier2ProfileRepo(engine)


@lru_cache()
def get_tier3_profile_repo() -> Tier3ProfileRepo:
    engine = get_sql_engine()
    return Tier3ProfileRepo(engine)


@lru_cache()
def get_hot_param_db() -> HotEmissionParamDb:
    engine = get_sql_engine()
    with engine.connect() as connection:
        hot_params = iter(PostgresHotEmissionParamSource(connection))
        return HotEmissionParamDb(hot_params)


@lru_cache()
def get_milage_correction_db() -> ColdMilageCorrectionDb:
    with (
        data.MILAGE_CORRECTION_CO.open() as co_file,
        data.MILAGE_CORRECTION_NOX.open() as nox_file,
        data.MILAGE_CORRECTION_VOC.open() as voc_file,
        data.MILAGE_CORRECTION_EC.open() as ec_file,
    ):
        co = iter(MilageCorrectionCSVSource(co_file))
        nox = iter(MilageCorrectionCSVSource(nox_file))
        voc = iter(MilageCorrectionCSVSource(voc_file))
        ec = iter(MilageCorrectionCSVSource(ec_file))
        params = itertools.chain(co, nox, voc, ec)

        return ColdMilageCorrectionDb(params)


@lru_cache()
def get_cold_param_db() -> ColdEmissionParamDb:
    with (
        data.COLD_PARAM_CO.open() as co_file,
        data.COLD_PARAM_NOX.open() as nox_file,
        data.COLD_PARAM_VOC.open() as voc_file,
        data.COLD_PARAM_EC.open() as ec_file,
        data.COLD_PARAM_CH4.open() as ch4_file,
    ):
        co = iter(CSVColdParamSource(co_file))
        nox = iter(CSVColdParamSource(nox_file))
        voc = iter(CSVColdParamSource(voc_file))
        ec = iter(CSVColdParamSource(ec_file))
        ch4 = iter(CSVCH4ColdParamSource(ch4_file))
        params = itertools.chain(co, nox, voc, ec, ch4)

        return ColdEmissionParamDb(params)
