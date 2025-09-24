from io import BytesIO
from typing import Any, Iterable, Iterator

import pyarrow
from pyarrow import Table
from pyarrow.parquet import ParquetWriter


class ParquetEmissionStream:
    def __init__(self, rows: Iterable[dict[str, Any]], batch_size: int = 10000) -> None:
        self.__rows = rows
        self.__batch_size = batch_size
        self.__io_buffer = BytesIO()
        self.__dict_buffer: list[dict[str, Any]] = []
        self.__schema = pyarrow.schema(
            [
                ("road_id", pyarrow.int64()),
                ("category_name", pyarrow.string()),
                ("fuel_name", pyarrow.string()),
                ("compatible_fuel", pyarrow.string()),
                ("tech_name", pyarrow.string()),
                ("engine_tech", pyarrow.string()),
                ("size_name", pyarrow.string()),
                ("class_name", pyarrow.string()),
                ("aadt", pyarrow.float64()),
                ("engine_condition", pyarrow.string()),
                ("context", pyarrow.string()),
                ("energy_consumption", pyarrow.float64()),
                ("fuel_consumption", pyarrow.float64()),
                ("Pb", pyarrow.float64()),
                ("Cd", pyarrow.float64()),
                ("Cu", pyarrow.float64()),
                ("Cr", pyarrow.float64()),
                ("Ni", pyarrow.float64()),
                ("Se", pyarrow.float64()),
                ("Zn", pyarrow.float64()),
                ("Hg", pyarrow.float64()),
                ("As", pyarrow.float64()),
                ("CO2", pyarrow.float64()),
                ("CO", pyarrow.float64()),
                ("NOx", pyarrow.float64()),
                ("CH4", pyarrow.float64()),
                ("NMVOC", pyarrow.float64()),       
            ]
        )
        self.__writer = ParquetWriter(self.__io_buffer, schema=self.schema, compression="brotli")


    @property
    def schema(self):
        return self.__schema

    @property
    def batch_size(self) -> int:
        return self.__batch_size 


    def __process_buffer(self) -> bytes:
        batch = Table.from_pylist(self.__dict_buffer)
        self.__writer.write(batch)
        self.__dict_buffer.clear()
        value = self.__io_buffer.getvalue()
        self.__io_buffer.seek(0)
        self.__io_buffer.truncate(0)

        return value


    def __iter__(self) -> Iterator[bytes]:
        for row in self.__rows:
            self.__dict_buffer.append(row)
            if len(self.__dict_buffer) == self.batch_size:
                yield self.__process_buffer()

        yield self.__process_buffer()
        
        # When closing the writer, the closing bytes are written to the buffer
        self.__writer.close()
        yield self.__io_buffer.getvalue()
