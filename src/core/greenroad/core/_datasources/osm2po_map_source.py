from __future__ import annotations

from pathlib import Path
from typing import IO, TYPE_CHECKING, overload

from greenroad.core._datasources.sqlalchamy_source import SqlAlchemySource
from sqlalchemy import text
from ..model import EmissionRoad

if TYPE_CHECKING:
    from typing import Any, Dict, Iterator, Optional

    from sqlalchemy.engine import Connectable


class OSM2POMapSource:
    @overload
    def __init__(
        self,
        file: str,
        map_id: str,
        connection: Connectable,
        osm2po_table: str = "osm_2po_4pgr",
    ) -> None:
        ...

    @overload
    def __init__(
        self,
        file: Path,
        map_id: str,
        connection: Connectable,
        osm2po_table: str = "osm_2po_4pgr",
    ) -> None:
        ...

    @overload
    def __init__(
        self,
        file: IO,
        map_id: str,
        connection: Connectable,
        osm2po_table: str = "osm_2po_4pgr",
    ) -> None:
        ...

    def __init__(
        self,
        file,
        map_id: str,
        connection: Connectable,
        osm2po_table: str = "osm_2po_4pgr",
    ) -> None:
        self.__sql: Optional[str] = None

        if isinstance(file, str):
            file = Path(file)
        if isinstance(file, Path):
            file = open(file, "rb")

        self.__file: IO[bytes] = file
        self.__connection = connection
        self.__map_id = map_id
        self.__osm2po_table = osm2po_table

    @property
    def map_id(self) -> str:
        return self.__map_id

    @property
    def has_geometries(self) -> bool:
        return True

    @property
    def routable(self) -> bool:
        return True

    @property
    def osm2po_table(self) -> str:
        return self.__osm2po_table

    def __iter__(self) -> Iterator[EmissionRoad]:
        byte_string = self.__file.read()
        # Use the pg_temp schema alias such the osm2po table will be removed when the session is over.
        self.__connection.execute(text("SET search_path TO pg_temp, public;"))
        sql = text(byte_string.decode("utf-8"))
        self.__connection.execute(sql)

        query = f"""
SELECT id,
       osm_id,
       osm_name       AS name,
       osm_source_id,
       osm_target_id,
       class_name     AS clazz,
       flags,
       source,
       target,
       km * 1000      AS length,
       kmh            AS osm_speed_limit,
       cost,
       reverse_cost,
       geom_way       AS geom,
       'unknown'      AS context
FROM {self.osm2po_table}
    INNER JOIN dims.dim_road_class on clazz = class_no;
"""
        for row in SqlAlchemySource(self.__connection, query):
            yield EmissionRoad.parse_obj(row)