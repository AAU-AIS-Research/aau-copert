from __future__ import annotations

from typing import TYPE_CHECKING

from greenroad.core.model import (
    ColdEmissionParameter,
    CompatibleFuelMap,
    FuelMap,
)
from pygrametl.datasources import CSVSource

if TYPE_CHECKING:
    from typing import Iterator


class CSVColdParamSource(CSVSource):
    def __init__(self, f: Iterator) -> None:
        fieldnames = [
            "category",
            "fuel",
            "size",
            "euro_norm",
            "pollutant",
            "range",
            "month",
            "alpha",
            "beta",
            "gamma",
            "min_speed",
            "max_speed",
            "min_temperature",
            "max_temperature",
        ]
        # Skip header row
        next(f)
        # pydantic does not allow key to be of type NoneType, therefore restkey="None"
        super().__init__(f, fieldnames, restkey="None")

    def __next__(self) -> ColdEmissionParameter:
        row = super().__next__()

        # Skip month duplications
        while row["month"].lower() != "january":
            row = super().__next__()

        row["compatible_fuel"] = CompatibleFuelMap.get(row["fuel"]).name
        row["fuel"] = FuelMap.get(row["fuel"]).name
        
        return ColdEmissionParameter.parse_obj(row)

    def __iter__(self) -> Iterator[ColdEmissionParameter]:
        while True:
            try:
                yield next(self)
            except StopIteration:
                break
