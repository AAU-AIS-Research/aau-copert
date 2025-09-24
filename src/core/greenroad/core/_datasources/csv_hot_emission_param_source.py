from __future__ import annotations
from typing import TYPE_CHECKING

from csv import DictReader
from greenroad.core.model import HotEmissionParameter

if TYPE_CHECKING:
    from pathlib import Path
    from typing import Iterator


class CsvHotEmissionParamSource:
    def __init__(self, file: Path, delimiter: str = ";") -> None:
        self.__file = file
        self.__delimiter = delimiter

    def __optional_float(self, val: str) -> float | None:
        return None if val is None or not val else float(val)

    def __iter__(self) -> Iterator[HotEmissionParameter]:
        with self.__file.open() as f:
            for row in DictReader(f, delimiter=self.__delimiter):
                row["load"] = self.__optional_float(row["load"])
                row["road_slope"] = self.__optional_float(row["road_slope"])
                yield HotEmissionParameter.parse_obj(row)
