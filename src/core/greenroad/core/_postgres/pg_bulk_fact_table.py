from typing import List

from greenroad.core.typing import BulkLoader
from pygrametl.tables import BulkFactTable


class PgBulkFact(BulkFactTable):
    def __init__(
        self,
        table: str,
        schema: str,
        keyrefs: List[str],
        measures: List[str],
        bulkloader: BulkLoader,
        dependencies=(),
        usefilename=True,
        bulksize=100000,
    ):
        self._schema = schema
        self._table = table
        self.all = list(keyrefs) + list(measures)
        self.keyrefs = keyrefs
        self.measures = measures

        super().__init__(
            name=f'"{schema}"."{table}"',
            keyrefs=keyrefs,
            measures=measures,
            bulkloader=bulkloader,
            nullsubst="\\N",
            dependson=dependencies,
            usefilename=usefilename,
            bulksize=bulksize,
        )

    @property
    def schema(self):
        return self._schema

    @property
    def table(self):
        return self._table
