from __future__ import annotations

from typing import TYPE_CHECKING, List

import pydantic
from greenroad.core.dto import MonthlyTemperature, ProfileMeta
from greenroad.core.errors import ProfileNotFoundError
from greenroad.core.model import Congestion, FuelBlend, Tier3Profile, VehicleType
from sqlalchemy.sql import text

if TYPE_CHECKING:
    from sqlalchemy.engine import Engine


class Tier3ProfileRepo:
    def __init__(self, engine: Engine) -> None:
        self.__engine = engine

    def get_profile_meta(self, profile_id: str) -> ProfileMeta:
        query = """
SELECT profile_meta_no AS no, 
       profile_id      AS id,
       dsc             AS description
FROM tier3.profile_meta 
WHERE profile_id = :profile_id;
"""
        with self.__engine.connect() as connection:
            result = connection.execute(text(query), profile_id=profile_id).fetchone()
            if result is None:
                raise ProfileNotFoundError(profile_id)
            return ProfileMeta.parse_obj(result)

    def get_congestion_profile(self, profile_id: str) -> List[Congestion]:
        query = """
WITH profile AS (
    SELECT profile_meta_no
    FROM tier3.profile_meta
    WHERE profile_id = :profile_id
)
SELECT class_name as road_class,
       morning_peak_aadt,
       afternoon_peak_aadt,
       off_peak_aadt,
       morning_peak_speed,
       afternoon_peak_speed,
       off_peak_speed,
       pc_share,
       lcv_share,
       hdv_share,
       bus_share,
       l_cat_share

FROM tier3.congestion_profile
    INNER JOIN profile using (profile_meta_no)
    INNER JOIN dims.dim_road_class using (class_no)
"""
        with self.__engine.connect() as connection:
            result = connection.execute(text(query), profile_id=profile_id).fetchall()
            return pydantic.parse_obj_as(List[Congestion], result)

    def get_fuel_profile(self, profile_id: str) -> List[FuelBlend]:
        query = """
WITH profile AS (
    SELECT profile_meta_no
    FROM tier3.profile_meta
    WHERE profile_id = :profile_id
)
SELECT fuel_name AS "name",
       energy_content,
       h_to_c,
       o_to_c,
       density,
       s,
       pb,
       cd,
       cu,
       cr,
       ni,
       se,
       zn,
       hg,
       arsenic
FROM tier3.fuel_profile
    INNER JOIN profile USING (profile_meta_no)
    INNER JOIN dims.dim_fuel USING (fuel_no);
"""
        with self.__engine.connect() as connection:
            result = connection.execute(text(query), profile_id=profile_id).fetchall()
            return pydantic.parse_obj_as(List[FuelBlend], result)

    def get_temperature_profile(self, profile_id: str) -> List[MonthlyTemperature]:
        query = """
WITH profile AS (
    SELECT profile_meta_no
    FROM tier3.profile_meta
    WHERE profile_id = :profile_id
)
SELECT month_no AS month,
       max_temp,
       min_temp,
       avg_temp
FROM tier3.temperature_profile
    INNER JOIN profile USING (profile_meta_no);
"""
        with self.__engine.connect() as connection:
            result = connection.execute(text(query), profile_id=profile_id).fetchall()
            return pydantic.parse_obj_as(List[MonthlyTemperature], result)

    def get_vehicle_types(self, profile_id: str) -> List[VehicleType]:
        query = """
WITH profile AS (
    SELECT profile_meta_no
    FROM tier3.profile_meta
    WHERE profile_id = :profile_id
)
SELECT category_name AS "category",
       f1.fuel_name  AS fuel,
       f2.fuel_name  AS compatible_fuel,
       size_name     AS size,
       tech_name     AS euro_norm,
       eng_tech      AS engine_tech,
       share
FROM tier3.profile AS pr
    INNER JOIN profile              USING (profile_meta_no)
    INNER JOIN dims.dim_category    USING (category_no)
    INNER JOIN dims.dim_fuel AS f1  USING (fuel_no)
    INNER JOIN dims.dim_fuel AS f2  ON f2.fuel_no = compatible_fuel_no
    INNER JOIN dims.dim_cat_size    USING (cat_size_no)
    INNER JOIN dims.dim_technology  USING (tech_no)
    INNER JOIN dims.dim_engine_tech USING (eng_tech_no);
"""

        with self.__engine.connect() as connection:
            result = connection.execute(text(query), profile_id=profile_id).fetchall()
            return pydantic.parse_obj_as(List[VehicleType], result)

    def get_profile(self, profile_id: str) -> Tier3Profile:
        profile_meta = self.get_profile_meta(profile_id)
        congestion = self.get_congestion_profile(profile_id)
        fuel_blends = self.get_fuel_profile(profile_id)
        temperatures = self.get_temperature_profile(profile_id)
        vehicle_types = self.get_vehicle_types(profile_id)

        return Tier3Profile(
            id=profile_id,
            description=profile_meta.description,
            congestion=congestion,
            vehicle_types=vehicle_types,
            fuel_blends=fuel_blends,
            temperatures=temperatures,
        )

    def delete_profile(self, profile_id: str) -> None:
        query = """
WITH profile AS (
    SELECT profile_meta_no
    FROM tier3.profile_meta
    WHERE profile_id = :profile_id
), delete_fuel_profile AS (
    DELETE
    FROM tier3.fuel_profile AS pf1 USING profile AS pf2
    WHERE pf1.profile_meta_no = pf2.profile_meta_no
), delete_congestion_profile AS (
    DELETE
    FROM tier3.congestion_profile AS pf1 USING profile AS pf2
    WHERE pf1.profile_meta_no = pf2.profile_meta_no
), delete_temperature_profile AS (
    DELETE
    FROM tier3.temperature_profile AS pf1 USING profile AS pf2
    WHERE pf1.profile_meta_no = pf2.profile_meta_no
), delete_profile AS (
    DELETE
    FROM tier3.profile AS pf1 USING profile AS pf2
    WHERE pf1.profile_meta_no = pf2.profile_meta_no
)
DELETE
FROM tier3.profile_meta
WHERE profile_id = :profile_id;        
"""
        with self.__engine.begin() as connection:
            connection.execute(text(query), profile_id=profile_id)
