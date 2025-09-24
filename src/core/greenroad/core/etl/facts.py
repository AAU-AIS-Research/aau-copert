from __future__ import annotations

from typing import TYPE_CHECKING

from greenroad.core import postgres
from greenroad.core.etl.extensions import SqlAlchemyBulkFactTable
from greenroad.core.schema import public, tier1, tier2, tier3

if TYPE_CHECKING:
    from typing import Any, Callable, Optional, Sequence

    from greenroad.core.typing import BulkLoader
    from sqlalchemy import Table


class CommonBulkFact(SqlAlchemyBulkFactTable):
    def __init__(
        self,
        table: Table,
        bulkloader: BulkLoader,
        keyrefs: Optional[Sequence[str]] = None,
        measures: Optional[Sequence[str]] = None,
        fieldsep: str = "\t",
        rowsep: str = "\n",
        nullsubst="\\N",
        tempdest=None,
        bulksize=500000,
        usefilename=True,
        strconverter: Callable[[Any, str], str] = postgres.str_converter,
        encoding="utf-8",
        dependson=(),
    ):
        super().__init__(
            table,
            bulkloader,
            keyrefs,
            measures,
            fieldsep,
            rowsep,
            nullsubst,
            tempdest,
            bulksize,
            usefilename,
            strconverter,
            encoding,
            dependson,
        )


class RoadFact(CommonBulkFact):
    def __init__(self, bulkloader: BulkLoader, dependencies=()):
        super().__init__(
            table=public.ROAD_FACT, bulkloader=bulkloader, dependson=dependencies
        )


###################################################################################################
# region Tier1
###################################################################################################
class Tier1Profile(CommonBulkFact):
    def __init__(
        self,
        bulkloader: BulkLoader,
        dependencies=(),
    ):
        super().__init__(
            table=tier1.PROFILE, dependson=dependencies, bulkloader=bulkloader
        )


class Tier1CongestionProfile(CommonBulkFact):
    def __init__(
        self,
        bulkloader: BulkLoader,
        dependencies=(),
    ) -> None:
        super().__init__(
            table=tier1.CONGESTION_PROFILE,
            dependson=dependencies,
            bulkloader=bulkloader,
        )


class Tier1RoadEmissionFact(CommonBulkFact):
    def __init__(
        self,
        bulkloader: BulkLoader,
        bulksize: int = 100000,
        dependencies=(),
    ):
        super().__init__(
            table=tier1.ROAD_EMISSION,
            bulkloader=bulkloader,
            dependson=dependencies,
            bulksize=bulksize,
        )

    @classmethod
    def create(cls, bulkloader: BulkLoader, bulksize: int) -> SqlAlchemyBulkFactTable:
        return cls(bulkloader=bulkloader, bulksize=bulksize)


# endregion
###################################################################################################
# region Tier2
###################################################################################################
class Tier2Profile(CommonBulkFact):
    def __init__(
        self,
        bulkloader: BulkLoader,
        dependencies=(),
    ) -> None:
        super().__init__(
            table=tier2.PROFILE, dependson=dependencies, bulkloader=bulkloader
        )


class Tier2CongestionProfile(CommonBulkFact):
    def __init__(
        self,
        bulkloader: BulkLoader,
        dependencies=(),
    ) -> None:
        super().__init__(
            table=tier2.CONGESTION_PROFILE,
            dependson=dependencies,
            bulkloader=bulkloader,
        )


class Tier2RoadEmissionFact(CommonBulkFact):
    def __init__(
        self,
        bulkloader: BulkLoader,
        bulksize: int = 100000,
        dependencies=(),
    ):
        super().__init__(
            table=tier2.ROAD_EMISSION,
            dependson=dependencies,
            bulkloader=bulkloader,
            bulksize=bulksize,
        )

    @classmethod
    def create(cls, bulkloader: BulkLoader, bulksize: int) -> SqlAlchemyBulkFactTable:
        return cls(bulkloader=bulkloader, bulksize=bulksize)


# endregion
###################################################################################################
# region Tier3
###################################################################################################
class Tier3Profile(CommonBulkFact):
    def __init__(
        self,
        bulkloader: BulkLoader,
        dependencies=(),
    ) -> None:
        super().__init__(
            table=tier3.PROFILE, dependson=dependencies, bulkloader=bulkloader
        )


class Tier3CongestionProfile(CommonBulkFact):
    def __init__(
        self,
        bulkloader: BulkLoader,
        dependencies=(),
    ) -> None:
        super().__init__(
            table=tier3.CONGESTION_PROFILE,
            dependson=dependencies,
            bulkloader=bulkloader,
        )


class Tier3FuelProfile(CommonBulkFact):
    def __init__(
        self,
        bulkloader: BulkLoader,
        dependencies=(),
    ) -> None:
        super().__init__(
            table=tier3.FUEL_PROFILE, dependson=dependencies, bulkloader=bulkloader
        )


class Tier3TemperatureProfile(CommonBulkFact):
    def __init__(
        self,
        bulkloader: BulkLoader,
        dependencies=(),
    ) -> None:
        super().__init__(
            table=tier3.TEMPERATURE_PROFILE,
            dependson=dependencies,
            bulkloader=bulkloader,
        )


# endregion
###################################################################################################
