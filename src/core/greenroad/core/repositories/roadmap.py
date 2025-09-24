import pydantic
from sqlalchemy.engine import Engine
from sqlalchemy.sql import text

from greenroad.core.model import Map


class RoadMapRepo(object):
    def __init__(self, engine: Engine) -> None:
        self.__engine = engine

    def get_map_by_name(self, name: str) -> Map:
        query = """--sql
SELECT road_map_no,
       map_name,
       routable,
       has_geoms
FROM dims.dim_road_map
WHERE map_name = %s;
"""
        with self.__engine.begin() as connection:
            cursor = connection.execute(query, [name])
            result = cursor.fetchone()
        return Map.parse_obj(result)

    def get_all_maps(self) -> list[Map]:
        query = """
SELECT road_map_no,
       map_name,
       routable,
       has_geoms
FROM dims.dim_road_map;        
"""
        with self.__engine.begin() as conn:
            result = conn.execute(query).fetchall()
            return pydantic.parse_obj_as(list[Map], result)

    def delete_map(self, name: str) -> None:
        query = """
WITH road_map AS (
    SELECT road_map_no
    FROM dims.dim_road_map
    WHERE map_name = :map_id
), delete_tier1_emissions AS (
    DELETE
    FROM tier1.road_emission AS d USING road_map AS m
    WHERE d.road_map_no = m.road_map_no
), delete_tier2_emissions AS (
    DELETE
    FROM tier2.road_emission AS d USING road_map AS m
    WHERE d.road_map_no = m.road_map_no
), delete_fact_road AS (
    DELETE
    FROM public.fact_road AS d USING road_map AS m
    WHERE d.road_map_no = m.road_map_no
), delete_dangeling_geometries AS (
    DELETE
    FROM dims.dim_road_geom
    WHERE NOT EXISTS (
        SELECT FROM public.fact_road
        WHERE fact_road.road_geom_no = dim_road_geom.road_geom_no
    )
)
DELETE
FROM dims.dim_road_map AS m1 USING road_map AS m2
WHERE m1.road_map_no = m2.road_map_no;
"""
        with self.__engine.begin() as conn:
            conn.execute(text(query), map_id=name)
