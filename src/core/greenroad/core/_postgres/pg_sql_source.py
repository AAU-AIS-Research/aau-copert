from typing import Any, List, Optional, Sequence
from pygrametl.datasources import SQLSource

class PgSQLSource(SQLSource):
    def __init__(
        self,
        connection,
        query,
        names=(),
        initsql=None,
        parameters=None,
    ):
        super().__init__(connection, query, names, initsql, "random_cursor_name", parameters)
        self.cursor.scrollable = False
        self.cursor.withhold = False

    @classmethod
    def create(
        cls,
        connection,
        query: str,
        names: Sequence[str] = (),
        initsql: Optional[str] = None,
        parameters: Optional[List[Any]] = None,
    ) -> SQLSource:
        return cls(
            connection=connection,
            query=query,
            names=names,
            initsql=initsql,
            parameters=parameters,
        )
