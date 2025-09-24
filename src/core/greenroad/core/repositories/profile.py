from typing import Iterable

from greenroad.core.model import Profile, Tier
from sqlalchemy.engine import Engine
from sqlalchemy.sql import text


class ProfileRepo:
    def __init__(self, engine: Engine) -> None:
        self.__engine = engine

    def get_all(self, tier: Tier) -> Iterable[Profile]:
        schema = self.__get_schema(tier)
        query = text(
            f'SELECT profile_meta_no, profile_id, dsc FROM "{schema}"."profile_meta";'
        )

        with self.__engine.connect() as connection:
            cursor = connection.execute(query)
            for row in cursor.fetchall():
                yield Profile.parse_obj(row)

    def get_by_name(self, name: str, tier: Tier) -> Profile:
        schema = self.__get_schema(tier)
        query = text(
            f'SELECT profile_meta_no, profile_id, dsc FROM "{schema}"."profile_meta" where profile_id = %s;'
        )

        with self.__engine.connect() as connection:
            cursor = connection.execute(query, [name])
            return Profile.parse_obj(cursor.fetchone())

    def __get_schema(self, tier: Tier) -> str:
        if tier == Tier.TIER_1:
            return "tier1"
        elif tier == Tier.TIER_2:
            return "tier2"
        elif tier == Tier.TIER_3:
            return "tier3"
        else:
            raise ValueError("tier argument not recognizable")
