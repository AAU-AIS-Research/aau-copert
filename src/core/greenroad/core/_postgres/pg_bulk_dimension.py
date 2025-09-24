from typing import List, Optional
from greenroad.core.typing import BulkLoader

from greenroad.core import postgres
from pygrametl import ConnectionWrapper
from pygrametl.tables import BulkDimension


class PgBulkDimension(BulkDimension):
    def __init__(
        self,
        table: str,
        schema: str,
        key: str,
        bulkloader: BulkLoader,
        attributes: List[str],
        lookupatts: List[str],
        rowexpander=None,
        cw: Optional[ConnectionWrapper]=None
    ):
        super().__init__(
            name=f"{schema}.{table}",
            key=key,
            attributes=attributes,
            lookupatts=lookupatts,
            bulkloader=bulkloader,
            strconverter=postgres.str_converter, # type: ignore # Custom row separetors are not allowed in PostreSQL   
            nullsubst="\\N",
            rowexpander=rowexpander,
            encoding="utf-8",
            targetconnection=cw
        )
        self._schema = schema
        self._table = table

    @property
    def schema(self):
        return self._schema

    @property
    def table(self):
        return self._table

    def analyze(self):
        query = f"""ANALYZE "{self.schema}"."{self.table}";"""
        cw: ConnectionWrapper = self.targetconnection
        cw.execute(query)