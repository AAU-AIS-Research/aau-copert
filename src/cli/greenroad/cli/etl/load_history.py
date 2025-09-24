import hashlib
from pathlib import Path
from typing import Union

from loguru import logger
from psycopg2.sql import SQL, Identifier
from pygrametl import ConnectionWrapper


class LoadHistory(object):
    def __init__(self, conn: ConnectionWrapper, schema="etl") -> None:
        self.__schema = schema
        self.__table = "load_history"
        self.__conn = conn
        self.__logger = logger

    @property
    def schema(self) -> str:
        return self.__schema

    @property
    def table(self) -> str:
        return self.__table

    def ensure_schema(
        self,
    ) -> None:
        query = """--sql
    create schema if not exists {schema};
    create table if not exists {table}(
        load_id            serial    primary key,
        original_timestamp timestamp not null,
        update_timestamp   timestamp not null,
        checksum           bytea     not null
    );
    create index if not exists {index} on {table}(checksum);
    """
        query = SQL(query).format(
            schema=Identifier(self.schema),
            table=Identifier(self.schema, self.table),
            index=Identifier(f"{self.table}_checksum_idx"),
        )
        self.__conn.execute(query)
        self.__conn.commit()

    def __get_checksum(self, filepath: Path) -> bytes:
        hashing = hashlib.sha256()

        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hashing.update(chunk)
        return hashing.digest()

    def __insert(self, checksum: bytes) -> int:
        query = """--sql
insert into {table}(original_timestamp, update_timestamp, checksum) 
    values(now(), now(), %s)
    returning load_id;
"""
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        self.__conn.execute(query, [checksum])
        load_id = self.__conn.fetchone()["load_id"]
        if not isinstance(load_id, int):
            raise ValueError("load_id should be of type int")

        return load_id

    def __update(self, checksum) -> int:
        query = """--sql
update {table}
set update_timestamp = now()
where checksum = %s returning load_id;
"""
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        self.__conn.execute(query, [checksum])

        load_id = self.__conn.fetchone()["load_id"]
        if not isinstance(load_id, int):
            raise ValueError("load_id should be of type int")

        return load_id

    def register(self, filepath: Path, update: bool = False) -> Union[int, None]:
        checksum = self.__get_checksum(filepath)
        query = """--sql
select load_id
from {table}
where checksum = %s;
    """
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        self.__conn.execute(query, [checksum])
        load_id = self.__conn.fetchone()["load_id"]

        if load_id is None:
            self.__logger.info("Loading {}", filepath)
            return self.__insert(checksum)
        elif update:
            self.__logger.info("Updating {}", filepath)
            return self.__update(checksum)

        self.__logger.info("{} already loaded", filepath)
        return None
