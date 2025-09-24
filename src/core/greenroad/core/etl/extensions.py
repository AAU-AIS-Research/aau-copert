from typing import Any, Callable, List, Optional, Protocol, Sequence

import pygrametl
from greenroad.core.typing import BulkLoader
from pygrametl import ConnectionWrapper
from pygrametl.tables import (
    BulkDimension,
    BulkFactTable,
    TypeOneSlowlyChangingDimension,
)
from sqlalchemy import Table


def _get__attributes(table: Table) -> List[str]:
    atts = []
    for c in table.c:
        if c.primary_key == False:
            atts.append(c.name)
    return atts


def _get_pkey(table: Table) -> str:
    keys = table.primary_key.columns.values()
    if len(keys) != 1:
        raise ValueError("A dimension should have exactly one primary key")
    return str(keys[0].name)


def _get_foreign_key_columns(table: Table) -> Sequence[str]:
    fkeys = []
    for fk in table.foreign_keys:
        fkeys.append(fk.parent.name)
    return fkeys


def _deduce_measures(table: Table) -> Sequence[str]:
    all_columns = {column.name for column in table.c}
    fkeys = _get_foreign_key_columns(table)

    all_columns.remove(_get_pkey(table))
    return list(all_columns.difference(fkeys))


class SqlAlchemyToolMixin(Protocol):
    targetconnection: ConnectionWrapper

    @property
    def table(self) -> Table:
        ...

    def analyze(self):
        query = f"ANALYZE {self.table.fullname};"
        self.targetconnection.execute(query)

    # def drop_constraints(self):
    #     ...

    # def drop_indices(self):
    #     ...


class SqlAlchemyBulkDimension(BulkDimension, SqlAlchemyToolMixin):
    def __init__(
        self,
        table: Table,
        bulkloader: BulkLoader,
        attributes: Optional[Sequence[str]] = None,
        lookupatts: Sequence[str] = (),
        idfinder=None,
        defaultidvalue=None,
        rowexpander=None,
        cachefullrows=False,
        fieldsep="\t",
        rowsep="\n",
        nullsubst=None,
        tempdest=None,
        bulksize=500000,
        usefilename=False,
        strconverter: Callable[[Any, str], str] = pygrametl.getdbfriendlystr,
        encoding=None,
        dependson=(),
        targetconnection: Optional[ConnectionWrapper] = None,
    ):
        super().__init__(
            name=table.fullname,
            key=_get_pkey(table),
            attributes=attributes or _get__attributes(table),
            lookupatts=lookupatts,
            bulkloader=bulkloader,
            idfinder=idfinder,
            defaultidvalue=defaultidvalue,
            rowexpander=rowexpander,
            cachefullrows=cachefullrows,
            fieldsep=fieldsep,
            rowsep=rowsep,
            nullsubst=nullsubst,
            tempdest=tempdest,
            bulksize=bulksize,
            usefilename=usefilename,
            strconverter=strconverter,  # type: ignore
            encoding=encoding,
            dependson=dependson,
            targetconnection=targetconnection,
        )

        self.__table: Table = table

    @property
    def table(self) -> Table:
        return self.__table


class SqlAlchemyTypeOneSlowlyChangingDimension(
    TypeOneSlowlyChangingDimension, SqlAlchemyToolMixin
):
    def __init__(
        self,
        table: Table,
        attributes: Optional[Sequence[str]] = None,
        lookupatts: Sequence[str] = (),
        type1atts: Sequence[str] = (),
        cachesize=10000,
        prefill=False,
        idfinder=None,
        usefetchfirst=False,
        cachefullrows=False,
        cw: Optional[ConnectionWrapper] = None,
    ):
        super().__init__(
            table.fullname,
            key=_get_pkey(table),
            attributes=attributes or _get__attributes(table),
            lookupatts=lookupatts,
            type1atts=type1atts,
            cachesize=cachesize,
            prefill=prefill,
            idfinder=idfinder,
            usefetchfirst=usefetchfirst,
            cachefullrows=cachefullrows,
            targetconnection=cw,
        )
        self.__table: Table = table

    @property
    def table(self) -> Table:
        return self.__table


class SqlAlchemyBulkFactTable(BulkFactTable):
    def __init__(
        self,
        table: Table,
        bulkloader: BulkLoader,
        keyrefs: Optional[Sequence[str]] = None,
        measures: Optional[Sequence[str]] = None,
        fieldsep: str = "\t",
        rowsep: str = "\n",
        nullsubst=None,
        tempdest=None,
        bulksize=500000,
        usefilename=False,
        strconverter: Callable[[Any, str], str] = pygrametl.getdbfriendlystr,
        encoding=None,
        dependson=(),
    ):
        self.__keyrefs = keyrefs or _get_foreign_key_columns(table)
        self.__measures = measures or _deduce_measures(table)
        self.__all = list(self.__keyrefs) + list(self.__measures)
        super().__init__(
            name=table.fullname,
            keyrefs=self.__keyrefs,
            measures=self.__measures,
            bulkloader=bulkloader,
            fieldsep=fieldsep,
            rowsep=rowsep,
            nullsubst=nullsubst,
            tempdest=tempdest,
            bulksize=bulksize,
            usefilename=usefilename,
            strconverter=strconverter,  # type: ignore
            encoding=encoding,
            dependson=dependson,
        )
        self.__table: Table = table

    @property
    def table(self) -> Table:
        return self.__table

    @property
    def keyrefs(self) -> Sequence[str]:
        return self.__keyrefs

    @property
    def measures(self) -> Sequence[str]:
        return self.__measures

    @property
    def all(self) -> Sequence[str]:
        return self.__all
