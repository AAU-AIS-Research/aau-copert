from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from typing import Iterable

    from greenroad.core.model import (
        Categories,
        EuroStandards,
        HotEmissionParameter,
        Pollutants,
        CategorySizes,
    )


class HotEmissionParamDb:
    class Key(NamedTuple):
        category: Categories
        fuel: str
        compatible_fuel: str
        size: CategorySizes
        euro_standard: EuroStandards
        pollutant: Pollutants

    def __init__(self, params: Iterable[HotEmissionParameter]) -> None:
        self.__db: dict[Key, list[HotEmissionParameter]] = self.__build_db(params)

    def __build_db(
        self, params: Iterable[HotEmissionParameter]
    ) -> dict[Key, list[HotEmissionParameter]]:
        db: dict[Key, list[HotEmissionParameter]] = {}
        for param in params:
            key = Key(
                param.category,
                param.fuel,
                param.compatible_fuel,
                param.size,
                param.euro_norm,
                param.pollutant,
            )

            param_list = db.get(key)

            if param_list is None:
                db[key] = [param]
            else:
                param_list.append(param)

        return db

    def __get_nearest_slope(self, slope: float) -> float:
        return min(
            [-0.06, -0.04, -0.02, 0.0, 0.02, 0.04, 0.06],
            key=lambda x: abs(slope - x),
        )

    def __get_nearest_load(self, load: float) -> float:
        return min(
            [0.0, 0.5, 1.0],
            key=lambda x: abs(load - x),
        )

    def get(
        self,
        key: Key,
        engine_tech: str,
        traffic_mode: str,
        slope: float = 0,
        load: float = 0.5,
    ) -> HotEmissionParameter:
        candidates = self.__db[key]
        # If no candidate with the supplied engine technology is available, it should be ignored
        candidates = [
            x for x in candidates if x.engine_tech == engine_tech
        ] or candidates

        # If only one candidate is left, traffic mode, load, and slope is not available
        if len(candidates) == 1:
            return candidates[0]

        # If no candidate is available, then no parameter exist with traffic mode set
        # we therefore need to match all candidates based on slope and load
        candidates = [
            x for x in candidates if x.traffic_mode == traffic_mode
        ] or candidates

        # If only one candidate is left, load and slope is not available
        if len(candidates) == 1:
            return candidates[0]

        slope = self.__get_nearest_slope(slope)
        load = self.__get_nearest_load(load)
        # If more than one candidate is left load and slope must be available
        try:
            return next(
                x for x in candidates if x.road_slope == slope and x.load == load
            )
        except StopIteration as e:
            raise KeyError(str(key)) from e


Key = HotEmissionParamDb.Key
