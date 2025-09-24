from pathlib import Path
from pygrametl import ConnectionWrapper


def __truncate(conn: ConnectionWrapper):
    sql = "truncate table public.fact_tier2 restart identity;"
    conn.execute(sql)


def __insert_table_data(conn: ConnectionWrapper, batch: int):
    filepath = Path(__file__).parent.joinpath("insert_tier2_data.sql")
    with open(filepath, "r") as f:
        query = f.read()
        conn.execute(query, [batch])


def load(conn: ConnectionWrapper, batch: int):
    __truncate(conn)
    __insert_table_data(conn, batch)
