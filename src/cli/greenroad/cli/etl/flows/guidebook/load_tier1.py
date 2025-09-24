from pathlib import Path
from pygrametl import ConnectionWrapper

def __truncate(conn: ConnectionWrapper):
    sql = "truncate table fact_tier1 restart identity;"
    conn.execute(sql)


def load(conn: ConnectionWrapper, batch_no: int):
    __truncate(conn)

    path = Path(__file__).parent.joinpath("insert_tier1_data.sql")
    with open(path, "r") as f:
        conn.execute(f.read(), {"batch": batch_no})
