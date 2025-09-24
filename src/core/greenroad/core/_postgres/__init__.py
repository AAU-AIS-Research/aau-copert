from typing import Any

import pygrametl

PG_NAMING_CONVENTION = {
    "ix": "%(column_0_N_name)s_idx",
    "uq": "%(table_name)s_%(column_0_name)s_key",
    "ck": "%(table_name)s_%(constraint_name)s_check",
    "fk": "%(table_name)s_%(column_0_N_name)s_fkey",
    "pk": "%(table_name)s_pkey",
}


def str_converter(value: Any, nullsubst: Any):
    val: str = pygrametl.getdbfriendlystr(value, nullsubst)
    return val.replace("\n", "\\n")
