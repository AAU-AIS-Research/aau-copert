from pathlib import Path

from greenroad.core.schema import dim, public, tier1, tier2, tier3
from loguru import logger
from sqlalchemy.engine import Connection
from sqlalchemy.schema import CreateSchema

# TODO: Fully adopt SqlAlchemy objects for schema creation


def __execute(connection: Connection, jobs: list[tuple[str, str]]) -> None:
    for msg, query in jobs:
        logger.info(msg)
        connection.execute(query).close()


def __ensure_postgresql_schemas(connection: Connection) -> None:
    schemas = [
        public.PUBLIC_META,
        dim.DIM_META,
        tier1.TIER1_META,
        tier2.TIER2_META,
        tier3.TIER3_META,
    ]
    for schema in schemas:
        if not connection.dialect.has_schema(connection, schema.schema):  # type: ignore
            logger.info("Creating %s schema", schema.schema)
            connection.execute(CreateSchema(schema.schema))


def up(connection: Connection) -> None:
    up_dir = Path(__file__).parent.joinpath("up")
    if connection.dialect.name == "postgresql":
        __ensure_postgresql_schemas(connection)

    logger.info("Creating SqlAlchemy dim schema tables...")
    dim.DIM_META.create_all(connection)

    logger.info("Creating SqlAlchemy public schema tables...")
    public.PUBLIC_META.create_all(connection)

    logger.info("Creating SqlAlchemy tier1 schema tables...")
    tier1.TIER1_META.create_all(connection)
    logger.info("Creating SqlAlchemy tier2 schema tables...")
    tier2.TIER2_META.create_all(connection)
    logger.info("Creating SqlAlchemy tier3 schema tables...")
    tier3.TIER3_META.create_all(connection)

    jobs = [
        ("Creating dimension tables...", up_dir.joinpath("dims.sql").read_text()),
        ("Creating fact tables...", up_dir.joinpath("facts.sql").read_text()),
        ("Creating functions...", up_dir.joinpath("functions.sql").read_text()),
        (
            "Creating tier 1 tables and dependencies...",
            up_dir.joinpath("tier1.sql").read_text(),
        ),
        (
            "Creating tier 3 tables and dependencies...",
            up_dir.joinpath("tier3.sql").read_text(),
        ),
    ]
    __execute(connection, jobs)


def down(connection: Connection) -> None:
    down_dir = Path(__file__).parent.joinpath("down")
    logger.info("Dropping Tier 3 schema tables...")
    tier3.TIER3_META.drop_all(connection)
    logger.info("Dropping Tier 2 schema tables...")
    tier2.TIER2_META.drop_all(connection)
    logger.info("Dropping Tier 1 schema tables...")
    tier1.TIER1_META.drop_all(connection)

    jobs = [
        ("Dropping tier 3 function...", down_dir.joinpath("tier3.sql").read_text()),
        ("Dropping tier 1 views...", down_dir.joinpath("tier1.sql").read_text()),
        ("Dropping functions...", down_dir.joinpath("functions.sql").read_text()),
        ("Dropping fact tables...", down_dir.joinpath("facts.sql").read_text()),
        ("Dropping dimension tables...", down_dir.joinpath("dims.sql").read_text()),
    ]
    __execute(connection, jobs)

    dim.DIM_META.drop_all(connection)
