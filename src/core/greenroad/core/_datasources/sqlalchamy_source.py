from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import text

if TYPE_CHECKING:
    from typing import Any, Dict, Iterator, Optional
    from sqlalchemy.sql.elements import TextClause
    from sqlalchemy.engine import Connectable, Connection
    from sqlalchemy.engine.row import RowMapping


class SqlAlchemySource:
    def __init__(
        self,
        connection: Connectable,
        query: str,
        parameters: Optional[Dict[str, Any]] = None,
        max_row_buffer_size: int = 1000,
    ) -> None:
        self.__connection = connection
        self.__query = query
        self.__parameters = parameters
        self.__max_row_buffer_size = max_row_buffer_size

    @property
    def max_row_buffer_size(self) -> int:
        return self.__max_row_buffer_size

    @classmethod
    def create(
        cls,
        connection,
        query: str,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> SqlAlchemySource:
        return cls(connection, query, parameters)

    def __iter__(self) -> Iterator[Dict[str, Any]]:
        query: TextClause = text(self.__query)

        with self.__connection.connect() as connection:
            conn: Connection = connection.execution_options(stream_results=True, max_row_buffer=self.max_row_buffer_size)
            if self.__parameters:
                result = conn.execute(
                    query,
                    **self.__parameters
                )
            else:
                result = conn.execute(query)
        
        row: RowMapping
        for row in result.mappings():
            yield dict(row)

        result.close()
