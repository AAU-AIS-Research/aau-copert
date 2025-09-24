from typing import IO, Any, overload

from pygrametl import ConnectionWrapper
from sqlalchemy.engine import Connection, Connectable


class PgBulkLoader(object):

    @overload
    def __init__(self, conn: Connection) -> None:
        ...
    
    @overload
    def __init__(self, conn: Connectable) -> None:
        ...
    
    @overload
    def __init__(self, conn: ConnectionWrapper) -> None:
        ...
    
    def __init__(self, conn) -> None:
        if isinstance(conn, Connection):
            self.__connection = ConnectionWrapper(conn.connection, paramstyle="pyformat")
        elif isinstance(conn, ConnectionWrapper):
            self.__connection = conn


    @overload
    def __call__(
        self, name: str, attributes, fieldsep, rowsep, nullval, filehandle: str
    ) -> Any:
        pass

    @overload
    def __call__(
        self, name: str, attributes, fieldsep, rowsep, nullval, filehandle: IO[Any]
    ) -> Any:
        pass

    def __call__(
        self,
        name: str,
        attributes,
        fieldsep,
        rowsep,
        nullval,
        filehandle,
    ) -> None:
        if isinstance(filehandle, str):
            with open(filehandle, "r") as f:
                self.__bulkload(name, attributes, fieldsep, rowsep, nullval, f)
        else:
            self.__bulkload(name, attributes, fieldsep, rowsep, nullval, filehandle)

    def __bulkload(
        self,
        name: str,
        attributes,
        fieldsep,
        rowsep,
        nullval,
        filehandle: IO[Any],
    ):
        with self.__connection.cursor() as cursor:
            cursor.copy_expert(
                f"COPY {name} ({','.join(attributes)}) FROM STDIN WITH NULL '{nullval}' DELIMITER '{fieldsep}';",
                filehandle,
            )

    @classmethod
    def create(cls, connection) -> 'PgBulkLoader':
        return cls(connection)