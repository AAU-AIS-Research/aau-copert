from pathlib import Path

import sqlalchemy
import typer
from greenroad.core import utils
from greenroad.core.datasources import SqlAlchemySource
from greenroad.core.etl.facts import Tier1RoadEmissionFact
from greenroad.core.model import GreenRoadConfig
from greenroad.core.postgres import PgBulkLoader
from greenroad.core.services import (
    RoadEmissionLoader,
    Tier1ProfileLoader,
    Tier1ProfileReader,
    Tier1ProfileValidator,
    Tier1RoadEmissionCalculator,
    Tier1CongestionValidator
)
from greenroad.core.transformers import CopertEmissionTransformer
from loguru import logger
from psycopg2.errors import UniqueViolation
from tqdm import tqdm
from typer import Argument, Context, Option, Typer

from . import dependencies

group = Typer(name="tier1", help="Tier 1 toolkit")


@group.command()
def validate(input: Path = Argument(..., help="Path to the profile")) -> None:
    """
    Validates a tier 1 profile .xlsx file
    """
    reader = Tier1ProfileReader()
    congestion_validator = Tier1CongestionValidator()
    validator = Tier1ProfileValidator(congestion_validator)

    try:
        sheets = reader.read(input)
        validator.validate(sheets)
    except Exception as e:
        typer.echo(str(e))
    else:
        typer.echo("Profile is valid")


@group.command()
def load(
    ctx: Context,
    name: str = Argument(..., help="A profile name"),
    input: Path = Argument(..., help="Path to the profile"),
    description: str = Option(None, help="A profile description"),
) -> None:
    """Loads a tier 1 profile"""

    reader = Tier1ProfileReader()
    validator = Tier1ProfileValidator()

    logger.info("<Start>")
    engine = dependencies.get_db_engine(ctx)

    try:
        with engine.begin() as connection:
            bulk_loader = PgBulkLoader(connection)
            loader = Tier1ProfileLoader(validator, bulk_loader)
            loader.load(name, description, reader.read(input))
    except UniqueViolation:
        logger.error("A profile named %s already exist", name)

    logger.info("<End>")


@group.command()
def calculate_emissions(
    ctx: Context,
    profile_name: str = Argument(..., help="A profile name"),
    map_name: str = Argument(..., help="Name of the map to use"),
) -> None:
    """Calculate and store emissions based on a given profile and map"""
    logger.info("<Start>")
    config: GreenRoadConfig = ctx.obj["config"]
    url = utils.get_db_url(config)
    engine = sqlalchemy.create_engine(url)
    emission_transformer = CopertEmissionTransformer()

    with engine.connect() as producer, engine.begin() as consumer:
        calc = Tier1RoadEmissionCalculator(
            producer, SqlAlchemySource, emission_transformer
        )
        loader = RoadEmissionLoader(
            consumer,
            fact_factory=Tier1RoadEmissionFact,
            bulk_loader_factory=PgBulkLoader,
        )
        calculations = calc.calculate(profile_name, map_name)
        loader.load(tqdm(calculations))

    logger.info("<End>")
