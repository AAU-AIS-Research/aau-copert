from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, overload

if TYPE_CHECKING:
    from typing import IO, Any, Dict, Iterator, List, Optional, Sequence
    from greenroad.core.model import HotEmissionParameter, EmissionRoad
    from greenroad.core.services import RoadEmissionCalculator
    from pygrametl.tables import BulkFactTable
    from sqlalchemy import Table
    from sqlalchemy.engine import Connection
    from pandas import DataFrame


class BulkLoader(Protocol):
    @overload
    def __call__(
            self, name: str, attributes, fieldsep, rowsep, nullval, filehandle: str
    ) -> None:
        ...

    @overload
    def __call__(
            self, name: str, attributes, fieldsep, rowsep, nullval, filehandle: IO[Any]
    ) -> None:
        ...


class BulkLoaderFactory(Protocol):
    def create(self, connection) -> BulkLoader:
        ...


class DataSource(Protocol):
    def __iter__(self) -> Iterator[Dict[str, Any]]:
        ...


class SQLSourceFactory(Protocol):
    def create(
            self,
            connection,
            query: str,
            names: Sequence[str] = (),
            initsql: Optional[str] = None,
            parameters: Optional[List[Any]] = None,
    ) -> DataSource:
        ...


class RoadEmissionCalculatorFactory(Protocol):
    def create(
            self, connection: Connection, source_factory: SQLSourceFactory
    ) -> RoadEmissionCalculator:
        ...


class RoadEmissionFactFactory(Protocol):
    def create(self, bulkloader: BulkLoader, bulksize: int) -> BulkFactTable:
        ...


class TableQueryGenerator(Protocol):
    def __init__(self, table: Table):
        ...

    @property
    def table(self) -> Table:
        ...

    def drop_fkeys_query(self) -> str:
        ...

    def add_fkeys_query(self) -> str:
        ...


class RoadNetworkSource(Protocol):
    def __iter__(self) -> Iterator[EmissionRoad]:
        ...


class MapDataSource(RoadNetworkSource, Protocol):
    @property
    def map_id(self) -> str:
        ...

    @property
    def has_geometries(self) -> bool:
        ...

    @property
    def routable(self) -> bool:
        ...


class Tier3ModelSource(Protocol):
    def __iter__(self) -> Iterator[HotEmissionParameter]:
        ...


class CongestionValidator(Protocol):
    def validate(self, df: DataFrame) -> None:
        ...


class EmissionRoadValidator(Protocol):
    def validate(self, road: EmissionRoad):
        ...
