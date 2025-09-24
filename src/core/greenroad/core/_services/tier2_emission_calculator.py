from typing import Any, Iterator, Type

from greenroad.core.datasources import SqlAlchemySource
from greenroad.core.transformers import EmissionTransformer
from pygrametl.datasources import TransformingSource
from sqlalchemy.engine import Connection

from .tier1_emission_calculator import Tier1RoadEmissionCalculator


class Tier2RoadEmissionCalculator(Tier1RoadEmissionCalculator):
    def __init__(
        self,
        connection: Connection,
        source_factory: Type[SqlAlchemySource],
        emission_transformer: EmissionTransformer,
    ) -> None:
        super().__init__(connection, source_factory, emission_transformer)

    def calculate(self, profile_id: str, map_id: str) -> Iterator[dict[str, Any]]:
        query = """
with profile_test as (
    select profile_meta_no
    from tier2.profile_meta
    where profile_id = :profile
), model as (
    select category_no,
           fuel_no,
           cat_size_no,
           tech_no,
           share
    from profile_test
        left join tier2.profile using (profile_meta_no)
    where share > 0
), congestion as (
    select *
    from profile_test
        left join tier2.congestion_profile using(profile_meta_no)
)
select road_id,
       category_name,
       fuel_name,
       tech_name,
       size_name,
       class_name,
       case
           when category_name = 'passenger car' then coalesce(r.pc_share, c.pc_share)
           when category_name = 'light commercial vehicle' then coalesce(r.lcv_share, c.lcv_share)
           when category_name = 'heavy-duty vehicle' then coalesce(r.hdv_share, c.hdv_share)
           when category_name = 'bus' then coalesce(r.bus_share, c.bus_share)
           when category_name = 'l-category' then coalesce(r.l_cat_share, c.l_cat_share)
       end * model.share * coalesce(r.off_peak_aadt + r.morning_peak_aadt + r.afternoon_peak_aadt, c.aadt) as aadt,
       length / 1000                                                                                       as length,
       co                                                                                                  as "CO",
       nmvoc                                                                                               as "NMVOC",
       nox                                                                                                 as "NOx",
       n2o                                                                                                 as "N2O",
       nh3                                                                                                 as "NH3",
       pb                                                                                                  as "Pb",
       co2_lube                                                                                            as "CO2_lube",
       co2                                                                                                 as "CO2",
       pm2_5                                                                                               as "PM2_5",
       o_phenylenepyrene,
       benzo_k_fluoranthene,
       benzo_b_fluoranthene,
       benzo_a_pyrene
from dims.dim_road_map
    left join public.fact_road as r using (road_map_no)
    left join congestion       as c using (class_no)
    cross join model
    left join public.fact_tier2     using (category_no, fuel_no, tech_no, cat_size_no)
    left join dims.dim_category     using (category_no)
    left join dims.dim_fuel         using (fuel_no)
    left join dims.dim_cat_size     using (cat_size_no)
    left join dims.dim_technology   using (tech_no)
    left join dims.dim_road_class   using (class_no)
where map_name = :map;
"""
        source = self._source_factory.create(
            connection=self.connection,
            query=query,
            parameters={"profile": profile_id, "map": map_id},
        )
        yield from TransformingSource(source, self.emission_transformer)
