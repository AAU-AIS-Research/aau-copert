from __future__ import annotations

from typing import TYPE_CHECKING, overload

import openpyxl
from greenroad.core.model import EmissionRoad

if TYPE_CHECKING:
    from pathlib import Path
    from typing import IO, Any, Dict, Iterator, Tuple

    from openpyxl.cell.read_only import ReadOnlyCell


class ExcelMapSource:
    @overload
    def __init__(
        self, file: IO, map_id: str, has_geometries: bool, routable: bool
    ) -> None:
        pass

    @overload
    def __init__(
        self, file: Path, map_id: str, has_geometries: bool, routable: bool
    ) -> None:
        pass

    def __init__(self, file, map_id: str, has_geometries: bool, routable: bool):
        self.__map_id = map_id
        self.__has_geometries = has_geometries
        self.__routable = routable

        book = openpyxl.load_workbook(file, read_only=True, data_only=True)
        self.__sheet = book.worksheets[0]

    @property
    def map_id(self) -> str:
        return self.__map_id

    @property
    def has_geometries(self) -> bool:
        return self.__has_geometries

    @property
    def routable(self) -> bool:
        return self.__routable

    def __iter__(self) -> Iterator[EmissionRoad]:
        rows = self.__sheet.rows
        header: Tuple[ReadOnlyCell, ...] = next(rows)
        col_name_map = self.__create_column_map(header)

        row: Tuple[ReadOnlyCell, ...]
        for row in rows:
            mapping = {col_name_map[key]: row[key].value for key in col_name_map}
            yield EmissionRoad.parse_obj(mapping)

    def __create_column_map(self, header: Tuple[ReadOnlyCell, ...]) -> dict[int, Any]:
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

        col_map: Dict[int, Any] = {}
        for i, col in enumerate(header):
            name: str = col.value
            if name is None or not isinstance(name, str):
                continue

            map_result = mapping.get(name.lower())
            if map_result is None:
                continue
            col_map[i] = map_result

        return col_map
