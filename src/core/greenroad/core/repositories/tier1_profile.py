from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy.sql import text

if TYPE_CHECKING:
    from sqlalchemy.engine import Engine


class Tier1ProfileRepo:
    def __init__(self, engine: Engine) -> None:
        self.__engine = engine

    def delete_profile(self, profile_id: str):
        query = """
WITH profile AS (
    SELECT profile_meta_no
    FROM tier1.profile_meta
    WHERE profile_id = :profile_id
), delete_profile AS (
    DELETE
    FROM tier1.profile AS pf1 USING profile AS pf2
    WHERE pf1.profile_meta_no = pf2.profile_meta_no
), delete_emissions AS (
    DELETE
    FROM tier1.road_emission AS re USING profile AS pf2
    WHERE re.profile_meta_no = pf2.profile_meta_no
)
DELETE
FROM tier1.profile_meta
WHERE profile_id = :profile_id;
"""
        with self.__engine.begin() as connection:
            connection.execute(text(query), profile_id=profile_id)