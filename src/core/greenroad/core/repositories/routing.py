from __future__ import annotations

from pathlib import Path

import pydantic
from greenroad.core.errors import RoadMapError
from greenroad.core.model import Feature, Tier, Tier1EmissionDetail, Tier2EmissionDetail
from greenroad.core.repositories.roadmap import RoadMapRepo
from hashids import Hashids
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session
from sqlalchemy.sql import text

from ..model import Point


class RoutingRepo:
    def __init__(self, engine: Engine, road_map: RoadMapRepo, hashids: Hashids) -> None:
        self.__engine = engine
        self.__road_map = road_map
        self.__hashids = hashids
        path = Path(__file__).parent.joinpath("sql")
        dijkstra = path.joinpath("dijkstra.sql").read_text()

        # Routing
        routing = (
            path.joinpath("get_route.sql").read_text().replace("{routing}", dijkstra)
        )

        tier1_profile = path.joinpath("tier1_profile.sql").read_text()
        tier1_route_emissions = path.joinpath("tier1_route_emissions.sql").read_text()
        tier2_profile = path.joinpath("tier2_profile.sql").read_text()
        tier2_route_emissions = path.joinpath("tier2_route_emissions.sql").read_text()

        self.__tier1_routing = routing.replace("{profile}", tier1_profile).replace(
            "{emissions}", tier1_route_emissions
        )
        self.__tier2_routing = routing.replace("{profile}", tier2_profile).replace(
            "{emissions}", tier2_route_emissions
        )

        # Routing details
        routing_detail = (
            path.joinpath("get_route_detail.sql")
            .read_text()
            .replace("{routing}", dijkstra)
        )
        tier1_route_emissions_detail = path.joinpath(
            "tier1_route_emissions_detail.sql"
        ).read_text()
        tier2_route_emissions_detail = path.joinpath(
            "tier2_route_emissions_detail.sql"
        ).read_text()

        self.__tier1_routing_detail = routing_detail.replace(
            "{profile}", tier1_profile
        ).replace("{emissions}", tier1_route_emissions_detail)
        self.__tier2_routing_detail = routing_detail.replace(
            "{profile}", tier2_profile
        ).replace("{emissions}", tier2_route_emissions_detail)

    def __set_hashids(self, feature: Feature) -> None:
        if feature.id is None:
            raise ValueError("Feature id should not be of NoneType")

        ids = map(int, feature.id.split(","))
        feature.id = self.__hashids.encode(*ids)

    def route(
        self,
        profile: str,
        map_name: str,
        buffer_size: int,
        start: Point,
        end: Point,
        tier: Tier,
    ) -> Feature | None:
        if tier == Tier.TIER_1:
            routing = self.__tier1_routing
        elif tier == Tier.TIER_2:
            routing = self.__tier2_routing
        elif tier == Tier.TIER_3:
            raise NotImplementedError("Tier 3 routing is not yet implemented")
        else:
            raise ValueError("Unknown tier used for routing")

        road_map = self.__road_map.get_map_by_name(map_name)
        if not road_map.routable or not road_map.has_geoms:
            raise RoadMapError(
                "Road map must be both routable and contain road geometries"
            )

        with Session(self.__engine) as session:
            params = {
                "profile": profile,
                "road_map_no": road_map.road_map_no,
                "buffer_size": buffer_size,
                "x1": start.x,
                "y1": start.y,
                "x2": end.x,
                "y2": end.y,
                "xmin": min(start.x, end.x),
                "ymin": min(start.y, end.y),
                "xmax": max(start.x, end.x),
                "ymax": max(start.y, end.y),
            }
            cursor = session.execute(text(routing), params)
            row = cursor.fetchone()

            if row is None:
                return None

            feature = Feature.parse_obj(row[0])
            self.__set_hashids(feature)

        return feature

    def tier1_route_detail(
        self, profile: str, map_name: str, buffer_size: int, id: str
    ) -> list[Tier1EmissionDetail]:
        result = self.__route_detail(
            self.__tier1_routing_detail, profile, map_name, buffer_size, id
        )
        return pydantic.parse_obj_as(list[Tier1EmissionDetail], result)

    def tier2_route_detail(
        self, profile: str, map_name: str, buffer_size: int, id: str
    ) -> list[Tier2EmissionDetail]:
        result = self.__route_detail(
            self.__tier2_routing_detail, profile, map_name, buffer_size, id
        )
        return pydantic.parse_obj_as(list[Tier2EmissionDetail], result)

    def __route_detail(
        self, query: str, profile: str, map_name: str, buffer_size: int, id: str
    ):
        road_map = self.__road_map.get_map_by_name(map_name)
        if not road_map.routable or not road_map.has_geoms:
            raise RoadMapError(
                "Road map must be both routable and contain road geometries"
            )

        nodes = self.__hashids.decode(id)

        params = {
            "profile": profile,
            "buffer_size": buffer_size,
            "source": nodes[0],  # type: ignore - should not result in type error
            "target": nodes[1],  # type: ignore - should not result in type error
            "road_map_no": road_map.road_map_no,
        }

        with Session(self.__engine) as session:
            cursor = session.execute(text(query), params)
            return cursor.fetchall()
