from __future__ import annotations

import itertools
import logging
from logging import Logger
import os
from pathlib import Path
from typing import TYPE_CHECKING
from urllib import parse

from greenroad.core.model import GreenRoadConfig
from pandas import StringDtype

if TYPE_CHECKING:
    from typing import Any, Iterable, Iterator

    from pandas import DataFrame


def get_psycopg_dsn(conf: GreenRoadConfig) -> str:
    return (
        f"host={conf.database.host} "
        f"dbname={conf.database.db} "
        f"user={conf.database.user} "
        f"password={conf.database.password} "
        f"application_name={conf.database.application_name}"
    )


def get_db_url(conf: GreenRoadConfig) -> str:
    return (
        f"postgresql://{conf.database.user}"
        f":{parse.quote(conf.database.password)}"
        f"@{conf.database.host}"
        f"/{conf.database.db}"
        f"?application_name={conf.database.application_name}"
    )

def get_configs(path: Path | None = None) -> GreenRoadConfig:
    if path is None:
        str_path = os.getenv("GREENROAD_CONF")
        if str_path is None:
            raise ValueError(
                "If the --conf option is not set an environment variable GREENROAD_CONF must point to a configuration file"
            )
        path = Path(str_path)

    if not path.is_file():
        raise FileNotFoundError(f"{path} could not be found")

    return GreenRoadConfig.parse_raw(path.read_text())


def lower_df_columns(df: DataFrame) -> None:
    df.columns = df.columns.str.lower()


def lower_df_strdata(df: DataFrame) -> None:
    for col in df.columns:
        if df[col].dtype != StringDtype:
            continue
        df[col] = df[col].str.lower()


def get_csv_stream(
    rows: Iterator[dict[str, Any]],
    column_names: list[str] | None = None,
    col_sep: str = ";",
    row_sep: str = "\n",
) -> Iterable[str]:
    if column_names is None:
        first_row = next(rows)
        column_names = list(first_row.keys())
        rows = itertools.chain([first_row], rows)

    yield f"{col_sep.join(column_names)}{row_sep}"
    for row in rows:
        values = (str(row[col] or "") for col in column_names)
        yield f"{col_sep.join(values)}{row_sep}"


def calculate_co2(
    fuel_consumption: float, hydrogen_to_carbon: float, oxygen_to_carbon: float
) -> float:
    return (
        44.011
        * fuel_consumption
        / (12.011 + 1.008 * hydrogen_to_carbon + 16 * oxygen_to_carbon)
    )
