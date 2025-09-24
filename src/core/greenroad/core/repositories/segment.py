from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Dict, List, Tuple

import pydantic
from greenroad.core.errors import RoadMapError
from greenroad.core.model import Feature, Tier, Tier1EmissionDetail, Tier2EmissionDetail
from greenroad.core.repositories import RoadMapRepo
from pydantic import BaseModel
from sqlalchemy.engine import Engine, Row


class SegmentClass(BaseModel):
    class_no: int
    class_name: str


class SegmentRepo:
    class QueryType(Enum):
        SEGMENT_NEAR = 1
        SEGMENT_DETAIL = 2

    def __init__(self, engine: Engine, road_map: RoadMapRepo) -> None:
        self.__engine = engine
        self.__road_map = road_map
        sql_dir = Path(__file__).parent.joinpath("sql")
        self.__queries: Dict[Tuple[Tier, SegmentRepo.QueryType], str] = {
            (Tier.TIER_1, SegmentRepo.QueryType.SEGMENT_NEAR): sql_dir.joinpath(
                "tier1_segment_near.sql"
            ).read_text(),
            (Tier.TIER_1, SegmentRepo.QueryType.SEGMENT_DETAIL): sql_dir.joinpath(
                "tier1_segment_detail.sql"
            ).read_text(),
            (Tier.TIER_2, SegmentRepo.QueryType.SEGMENT_NEAR): sql_dir.joinpath(
                "tier2_segment_near.sql"
            ).read_text(),
            (Tier.TIER_2, SegmentRepo.QueryType.SEGMENT_DETAIL): sql_dir.joinpath(
                "tier2_segment_detail.sql"
            ).read_text(),
        }

    def get_segment_near(
        self, profile: str, map_name: str, lat: float, lng: float, tier: Tier
    ) -> Feature | None:
        road_map = self.__road_map.get_map_by_name(map_name)
        if not road_map.has_geoms:
            raise RoadMapError(
                "Road map does not contain geometries, hence spatial operations not possible."
            )

        with self.__engine.connect() as connection:
            query = self.__queries[(tier, SegmentRepo.QueryType.SEGMENT_NEAR)]
            curs = connection.execute(query, [lng, lat, road_map.road_map_no, profile])
            result = curs.fetchone()

        if result is None:
            return None

        return Feature.parse_obj(result[0])

    def tier1_segment_detail(
        self, profile: str, map_name: str, id: int
    ) -> List[Tier1EmissionDetail]:
        query = self.__queries[(Tier.TIER_1, SegmentRepo.QueryType.SEGMENT_DETAIL)]
        result = self.__segment_detail(query, profile, map_name, id)
        return pydantic.parse_obj_as(List[Tier1EmissionDetail], result)

    def tier2_segment_detail(
        self, profile: str, map_name: str, id: int
    ) -> List[Tier2EmissionDetail]:
        query = self.__queries[(Tier.TIER_2, SegmentRepo.QueryType.SEGMENT_DETAIL)]
        result = self.__segment_detail(query, profile, map_name, id)
        return pydantic.parse_obj_as(List[Tier2EmissionDetail], result)

    def __segment_detail(
        self, query: str, profile: str, map_name: str, id: int
    ) -> List[Row]:
        road_map = self.__road_map.get_map_by_name(map_name)

        with self.__engine.connect() as connection:
            curs = connection.execute(query, [profile, id, road_map.road_map_no])
            return curs.fetchall()
