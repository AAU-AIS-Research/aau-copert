from __future__ import annotations

from typing import TYPE_CHECKING

from greenroad.core.model import (
    FuelMap,
    MilageCorrectionFactor,
)
from pygrametl.datasources import CSVSource

if TYPE_CHECKING:
    from typing import Iterator


class MilageCorrectionCSVSource(CSVSource):
    def __init__(self, f: Iterator) -> None:
        fieldnames = ["category", "fuel", "size", "euro_norm", "pollutant", "cf"]
        # Skip header row
        next(f)
        # pydantic does not allow key to be of type NoneType, therefore restkey="None"
        super().__init__(f, fieldnames, restkey="None")

    def __next__(self) -> MilageCorrectionFactor:
        row = super().__next__()

        row["fuel"] = FuelMap.get(row["fuel"]).name
        row["cf"] = float(row["cf"])

        return MilageCorrectionFactor.parse_obj(row)

    def __iter__(self) -> Iterator[MilageCorrectionFactor]:
        while True:
            try:
                yield next(self)
            except StopIteration:
                break
