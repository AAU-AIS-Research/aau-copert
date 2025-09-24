from __future__ import annotations

from csv import DictReader
from pathlib import Path
from typing import TYPE_CHECKING, Iterable, overload

from ..model import EmissionRoad

if TYPE_CHECKING:
    from typing import Iterator


class CsvMapSource:
    @overload
    def __init__(self, data: str, map_id: str, delimiter: str = ";") -> None:
        ...

    @overload
    def __init__(self, data: Iterable[str], map_id: str, delimiter: str = ";") -> None:
        ...

    @overload
    def __init__(self, data: Path, map_id: str, delimiter: str = ";") -> None:
        ...

    def __init__(self, data, map_id: str, delimiter: str = ";") -> None:
        if isinstance(data, str):
            data = Path(data)
        if isinstance(data, Path):
            data = self.__path_to_iterable(data)
        if not isinstance(data, Iterable):
            raise ValueError("file argument must be of type str, Path, or IO")

        self.__data: Iterable[str] = data
        self.__map_id = map_id
        self.__delimiter = delimiter

    @property
    def map_id(self) -> str:
        return self.__map_id

    @property
    def has_geometries(self) -> bool:
        return False

    @property
    def routable(self) -> bool:
        return False

    def __path_to_iterable(self, file: Path) -> Iterable[str]:
        with file.open() as f:
            yield f.readline()

    def __iter__(self) -> Iterator[EmissionRoad]:
        mapping = {
            "road id": "id",
            "road class": "clazz",
            "length": "length",
            "context": "context",
            "off peak aadt": "off_peak_aadt",
            "morning peak aadt": "morning_peak_aadt",
            "afternoon peak aadt": "afternoon_peak_aadt",
            "off peak speed": "off_peak_speed",
            "morning peak speed": "morning_peak_speed",
            "afternoon peak speed": "afternoon_peak_speed",
            "passenger car": "pc_share",
            "light commercial vehicle": "lcv_share",
            "heavy-duty vehicle": "hdv_share",
            "bus": "bus_share",
            "l-category": "l_cat_share",
        }

        for row in DictReader(self.__data, delimiter=self.__delimiter):
            new_row = {}
            for key in row:
                key_map = mapping.get(key.lower())
                if key_map is None:
                    continue
                new_row[key_map] = row[key]
            yield EmissionRoad.parse_obj(new_row)
