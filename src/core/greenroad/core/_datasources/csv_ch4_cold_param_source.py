from __future__ import annotations

import itertools
from typing import TYPE_CHECKING

from greenroad.core.model import (
    ColdEmissionParameter,
    CompatibleFuelMap,
    FuelMap,
)
from pygrametl.datasources import CSVSource

if TYPE_CHECKING:
    from typing import Iterable, Iterator


class CSVCH4ColdParamSource(CSVSource):
    def __init__(self, f: Iterator) -> None:
        fieldnames = ["category", "fuel", "size", "euro_norm", "ef"]
        # Skip header row
        next(f)
        f = self.__append_missing_data(f)
        # pydantic does not allow key to be of type NoneType, therefore restkey="None"
        super().__init__(f, fieldnames, restkey="None")

    def __append_missing_data(self, data: Iterable):
        missing_data = ['"Passenger Cars","Petrol","2-Stroke","Conventional",0,']
        return itertools.chain(data, missing_data)

    def __next__(self) -> ColdEmissionParameter:
        row = super().__next__()

        row["compatible_fuel"] = CompatibleFuelMap.get(row["fuel"]).name
        row["fuel"] = FuelMap.get(row["fuel"]).name
        row["pollutant"] = "CH4"
        row["alpha"] = 0
        row["beta"] = 0

        ef = float(row["ef"])
        if ef == 1000000:
            ef = 0.620

        # gamma should be in grams not milligrams
        row["gamma"] = ef / 1000
        row["min_speed"] = 0
        row["max_speed"] = 0
        row["min_temperature"] = 0
        row["max_temperature"] = 0

        return ColdEmissionParameter.parse_obj(row)

    def __iter__(self) -> Iterator[ColdEmissionParameter]:
        while True:
            try:
                yield next(self)
            except StopIteration:
                break
