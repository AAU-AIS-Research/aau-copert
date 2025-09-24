from __future__ import annotations

from typing import TYPE_CHECKING

from greenroad.core.model import EmissionRoad
from sqlalchemy.sql import text

from .sqlalchamy_source import SqlAlchemySource

if TYPE_CHECKING:
    from typing import Iterator

    from sqlalchemy.engine import Connectable


class PostgresRoadNetworkSource:
    def __init__(
        self, connectable: Connectable, map_id: str, max_row_buffer_size: int = 1000
    ) -> None:
        self.__connectable = connectable
        self.__map_id = map_id
        query = """
with map as (
    select road_map_no
    from dims.dim_road_map
    where map_name = :map_id
)
select road_id       as id,
       class_name    as clazz,
       context_name  as context,
       length / 1000 as length,
       off_peak_aadt,
       morning_peak_aadt,
       afternoon_peak_aadt,
       off_peak_speed,
       morning_peak_speed,
       afternoon_peak_speed,
       pc_share,
       lcv_share,
       hdv_share,
       bus_share,
       lcv_share,
       l_cat_share
from public.fact_road
    inner join map using (road_map_no)
    inner join dims.dim_road_class using (class_no)
    inner join dims.dim_road_context using (road_context_no);
"""
        self.__source = SqlAlchemySource(
            connectable,
            query,
            {"map_id": map_id},
            max_row_buffer_size=max_row_buffer_size,
        )
    
    def __len__(self) -> int:
        with self.__connectable.connect() as connection:
            query = """
with map as (
    select road_map_no
    from dims.dim_road_map
    where map_name = :map_id
)
select count(*)
from public.fact_road
    inner join map using (road_map_no);
"""
            result = connection.execute(text(query), map_id=self.__map_id).first()
            return 0 if result is None else result["count"]

    def __iter__(self) -> Iterator[EmissionRoad]:
        for row in self.__source:
            yield EmissionRoad.parse_obj(row)
