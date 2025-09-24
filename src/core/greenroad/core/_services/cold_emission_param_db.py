from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from greenroad.core import tier3_utils
from greenroad.core.model import ColdEmissionParameter

if TYPE_CHECKING:
    from typing import Iterable

    from greenroad.core.model import (
        Categories,
        CategorySizes,
        EuroStandards,
        Pollutants,
    )


class ColdEmissionParameterList(list[ColdEmissionParameter]):
    def __init__(self) -> None:
        super().__init__()
        self.min_speed = 0
        self.max_speed = 0
        self.min_temperature = 0
        self.max_temperature = 0

    def append(self, element: ColdEmissionParameter) -> None:
        self.min_speed = min(self.min_speed, element.min_speed)
        self.max_speed = max(self.max_speed, element.max_speed)
        self.min_temperature = min(self.min_temperature, element.min_temperature)
        self.max_temperature = max(self.max_temperature, element.max_temperature)

        return super().append(element)


class ColdEmissionParamDb:
    class Key(NamedTuple):
        category: Categories
        fuel: str
        compatible_fuel: str
        size: CategorySizes
        euro_norm: EuroStandards
        pollutant: Pollutants

    def __init__(self, params: Iterable[ColdEmissionParameter]) -> None:
        self.__db: dict[Key, ColdEmissionParameterList] = self.__build_db(params)

    def __build_db(
        self, params: Iterable[ColdEmissionParameter]
    ) -> dict[Key, ColdEmissionParameterList]:
        # TODO: Make sure that speed and temperature combination is unique, maybe a data structure other than a simple list could be used here?
        db: dict[Key, ColdEmissionParameterList] = {}

        for param in params:
            key = Key(
                param.category,
                param.fuel,
                param.compatible_fuel,
                param.size,
                param.euro_norm,
                param.pollutant,
            )
            lookup = db.get(key)
            if lookup is None:
                param_list = ColdEmissionParameterList()
                param_list.append(param)
                db[key] = param_list
            else:
                lookup.append(param)
        return db

    def _calculate(
        self, speed: float, temperature: float, param: ColdEmissionParameter
    ) -> float:
        result = param.alpha * speed + param.beta * temperature + param.gamma
        return max(result, 1)

    def get(self, key: Key, speed: float, temperature: float) -> ColdEmissionParameter:
        candidates = self.__db[key]
        if len(candidates) == 1:
            return candidates[0]

        speed = tier3_utils.limit_value(
            speed, candidates.min_speed, candidates.max_speed
        )
        speed_filter = filter(lambda x: x.min_speed <= speed <= x.max_speed, candidates)

        temperature = tier3_utils.limit_value(
            temperature, candidates.min_temperature, candidates.max_temperature
        )
        temp_filter = filter(
            lambda x: x.min_temperature <= temperature <= x.max_temperature,
            speed_filter,
        )

        try:
            return list(temp_filter)[0]
        except IndexError as e:
            raise KeyError(f"{key}, Speed: {speed}, Temperature: {temperature}") from e


Key = ColdEmissionParamDb.Key
