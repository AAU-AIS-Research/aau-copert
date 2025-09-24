from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from typing import Iterable

    from greenroad.core.model import (
        Categories,
        CategorySizes,
        EuroStandards,
        MilageCorrectionFactor,
        Pollutants,
    )


class ColdMilageCorrectionDb:
    class Key(NamedTuple):
        category: Categories
        fuel: str
        size: CategorySizes
        euro_norm: EuroStandards
        pollutant: Pollutants

    def __init__(self, source: Iterable[MilageCorrectionFactor]) -> None:
        self.__db = self.__build_db(source)

    def __build_db(self, source: Iterable[MilageCorrectionFactor]) -> dict[Key, float]:
        db: dict[Key, float] = {}
        for row in source:
            # 1 is the default anyway
            if row.cf == 1:
                continue

            key = Key(row.category, row.fuel, row.size, row.euro_norm, row.pollutant)
            db[key] = row.cf

        return db

    def get(self, key: Key) -> float:
        return self.__db.get(key, 1)


Key = ColdMilageCorrectionDb.Key
