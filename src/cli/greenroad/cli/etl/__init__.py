import re
from abc import ABC, abstractmethod
from typing import Any, List, Optional, Union

import pygrametl
from psycopg2.sql import SQL, Identifier
from pygrametl import ConnectionWrapper

NONE_STR_PATTERN = re.compile("^$|na|n/a", re.IGNORECASE)


class PgCommonExpressions(ABC):
    @property
    @abstractmethod
    def schema(self) -> str:
        pass

    @property
    @abstractmethod
    def table(self) -> str:
        pass

    def _create_index(
        self,
        cw: ConnectionWrapper,
        columns: List[str],
        name: Optional[str] = None,
        method: Optional[str] = None,
        unique: bool = False,
    ):
        column_ids = [Identifier(column) for column in columns]
        params = {
            "name": Identifier(name or self._get_idx_name(columns)),
            "columns": SQL(", ").join(column_ids),
            "table": Identifier(self.schema, self.table),
        }
        query = "CREATE "
        if unique:
            query += "UNIQUE "

        query += "INDEX {name} ON {table} "

        if method:
            params["method"] = Identifier(method)
            query += "USING {method}"

        query += "({columns});"
        query = SQL(query).format(**params)
        cw.execute(query)

    def _drop_index(self, cw: ConnectionWrapper, name: str):
        query = "DROP INDEX IF EXISTS {name};"
        query = SQL(query).format(name=Identifier(self.schema, name))
        cw.execute(query)

    def _create_fkey(
        self,
        cw: ConnectionWrapper,
        columns: List[str],
        ref_table: str,
        name: Optional[str] = None,
        ref_schema: Optional[str] = None,
        ref_columns: Optional[List[str]] = None,
    ):
        column_ids = [Identifier(column) for column in columns]
        ref_column_ids = [Identifier(column) for column in ref_columns or columns]

        query = """--sql
alter table if exists {table}
add constraint {name}
foreign key ({columns})
references {ref_table}({ref_columns});
"""
        query = SQL(query).format(
            table=Identifier(self.schema, self.table),
            name=Identifier(name or self._get_fkey_name(columns)),
            columns=SQL(", ").join(column_ids),
            ref_table=Identifier(ref_schema or self.schema, ref_table),
            ref_columns=SQL(", ").join(ref_column_ids),
        )
        cw.execute(query)

    def _drop_fkey(self, cw: ConnectionWrapper, name: str):
        query = """--sql
alter table if exists {table}
drop constraint if exists {name};
"""
        query = SQL(query).format(
            table=Identifier(self.schema, self.table), name=Identifier(name)
        )
        cw.execute(query)

    def _create_pkey(
        self, cw: ConnectionWrapper, columns: List[str], name: Optional[str] = None
    ):
        query = """--sql
alter table if exists {table}
add constraint {name}
primary key ({columns});
"""
        column_ids = [Identifier(column) for column in columns]
        query = SQL(query).format(
            table=Identifier(self.schema, self.table),
            name=Identifier(name or self._get_pkey_name()),
            columns=SQL(", ").join(column_ids),
        )
        cw.execute(query)

    def _drop_pkey(self, cw, name: Optional[str] = None):
        query = """--sql
alter table if exists {table}
drop constraint if exists {name};
"""
        query = SQL(query).format(
            table=Identifier(self.schema, self.table),
            name=Identifier(name or self._get_pkey_name()),
        )
        cw.execute(query)

    def analyze(self, cw: ConnectionWrapper):
        query = "ANALYZE {table};"
        query = SQL(query).format(table=Identifier(self.schema, self.table))

    def _get_fkey_name(self, columns: List[str]) -> str:
        return f"{self.table}_{'_'.join(columns)}_fkey"

    def _get_idx_name(self, columns: List[str]) -> str:
        return f"{self.table}_{'_'.join(columns)}_idx"

    def _get_key_name(self, columns: List[str]) -> str:
        return f"{self.table}_{'_'.join(columns)}_key"

    def _get_pkey_name(self) -> str:
        return f"{self.table}_pkey"


def pg_str_converter(value: Any, nullsubst: Any):
    val: str = pygrametl.getdbfriendlystr(value, nullsubst)
    return val.replace("\n", "\\n")


def normalize_string(val: Optional[str]) -> Union[str, None]:
    return None if val is None else val.replace("\xa0", " ").replace("\u2013", "-")


def to_case_sensitive_string(val: Optional[str]) -> Union[str, None]:
    val = normalize_string(val)
    if val is None:
        return None

    return None if NONE_STR_PATTERN.match(val) else val.strip()


def to_case_insensitive_string(val: Optional[str]) -> Union[str, None]:
    result = to_case_sensitive_string(val)
    return None if result is None else result.lower()
