from pathlib import Path

from loguru import logger
from pygrametl import ConnectionWrapper

from ...load_history import LoadHistory
from . import load_guidebook, load_tier1, load_tier2


def process(input: Path, force: bool, conn: ConnectionWrapper) -> None:
    logger.info("Adding {} to load history", input)
    load_history = LoadHistory(conn)
    load_history.ensure_schema()
    if batch_id := load_history.register(input, force):
        logger.info("Loading guidebook...")
        load_guidebook.load(input, conn, batch_id)
        conn.commit()

        logger.info("Loading tier 1 model...")
        load_tier1.load(conn, batch_id)
        conn.commit()

        logger.info("Loading tier 2 model...")
        load_tier2.load(conn, batch_id)
        conn.commit()
