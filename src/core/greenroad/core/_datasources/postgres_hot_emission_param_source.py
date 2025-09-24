from __future__ import annotations

from typing import TYPE_CHECKING

from ..model import HotEmissionParameter
from .sqlalchamy_source import SqlAlchemySource

if TYPE_CHECKING:
    from typing import Iterator

    from sqlalchemy.engine import Connectable


class PostgresHotEmissionParamSource:
    def __init__(
        self, connectable: Connectable, max_row_buffer_size: int = 1000
    ) -> None:
        query = """--sql
SELECT category_name  AS category,
       f1.fuel_name   AS fuel,
       f2.fuel_name   AS compatible_fuel,
       size_name      AS size,
       tech_name      AS euro_norm,
       eng_tech       AS engine_tech,
       pollutant_name AS pollutant,
       traffic_mode,
       min_speed,
       max_speed,
       load,
       road_slope,
       alpha,
       beta,
       gamma,
       delta,
       epsilon,
       zeta,
       eta,
       reduction_factor
FROM public.fact_hot_emission_params
    INNER JOIN dims.dim_category     USING (category_no)
    INNER JOIN dims.dim_fuel AS f1   USING (fuel_no)
    INNER JOIN dims.dim_fuel AS f2   ON f2.fuel_no = compatible_fuel_no
    INNER JOIN dims.dim_cat_size     USING (cat_size_no)
    INNER JOIN dims.dim_technology   USING (tech_no)
    INNER JOIN dims.dim_engine_tech  USING (eng_tech_no)
    INNER JOIN dims.dim_pollutant    USING (pollutant_no)
    INNER JOIN dims.dim_traffic_mode USING (traffic_mode_no);
"""
        self.__source = SqlAlchemySource(
            connectable,
            query,
            max_row_buffer_size=max_row_buffer_size,
        )

    def __iter__(self) -> Iterator[HotEmissionParameter]:
        for row in self.__source:
            yield HotEmissionParameter.parse_obj(row)
