from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING

from greenroad.core.typing import BulkLoaderFactory, RoadEmissionFactFactory
from loguru import logger
from pygrametl.datasources import ProcessSource
from sqlalchemy.engine import Connection

if TYPE_CHECKING:
    from typing import Any, Iterable


class BulkPartitioner(object):
    def __init__(self, bulksize: int) -> None:
        self._bulksize = bulksize
        self._batch = 0
        self._cnt = -1

    def __call__(self, row: dict[str, Any]) -> Any:
        self._cnt += 1
        if self._cnt == self._bulksize:
            self._batch += 1
            self._cnt = -1

        return self._batch


class RoadEmissionLoader:
    def __init__(
        self,
        connection: Connection,
        fact_factory: RoadEmissionFactFactory,
        bulk_loader_factory: BulkLoaderFactory,
        bulk_size: int = 100000,
    ) -> None:
        self._connection = connection
        self.__fact_factory = fact_factory
        self.__bulk_loader_factory = bulk_loader_factory
        self.__bulk_size = bulk_size
        self._logger = logger

    @property
    def bulk_size(self) -> int:
        return self.__bulk_size

    def load(self, rows: Iterable[dict[str, Any]]) -> None:
        self.before_load()
        bulkloader = self.__bulk_loader_factory.create(self._connection)
        fact = self.__fact_factory.create(
            bulkloader=bulkloader, bulksize=self.bulk_size
        )

        self._logger.info("Loading data...")
        for row in ProcessSource(rows, batchsize=5000, queuesize=20):
            fact.insert(row)
        fact.endload()

        self.after_load()

    @abstractmethod
    def before_load(self) -> None:
        self._logger.info("On before load...")

    @abstractmethod
    def after_load(self) -> None:
        self._logger.info("On after load...")
