from pathlib import Path

import sqlalchemy
import typer
from greenroad.core import utils
from greenroad.core.datasources import SqlAlchemySource
from greenroad.core.etl.facts import Tier2RoadEmissionFact
from greenroad.core.model import GreenRoadConfig
from greenroad.core.postgres import PgBulkLoader
from greenroad.core.services import (
    RoadEmissionLoader,
    Tier2ProfileLoader,
    Tier2ProfileReader,
    Tier2ProfileValidator,
    Tier2RoadEmissionCalculator,
    Tier2CongestionValidator
)
from greenroad.core.transformers import CopertEmissionTransformer
from loguru import logger
from psycopg2.errors import UniqueViolation
from tqdm import tqdm
from typer import Argument, Context, Option, Typer
from . import dependencies

group = Typer(name="tier2", help="Tier 2 toolkit")


@group.command()
def validate(input: Path = Argument(..., help="Path to the profile")) -> None:
    """Validates a tier 2 profile .xlsx file"""
    reader = Tier2ProfileReader()
    congestion_validator = Tier2CongestionValidator()
    validator = Tier2ProfileValidator(congestion_validator)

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
    """Loads a tier 2 profile"""
    logger.info("<Start>")

    reader = Tier2ProfileReader()
    validator = Tier2ProfileValidator()
    
    try:
        engine = dependencies.get_db_engine(ctx)
        with engine.begin() as connection:
            bulk_loader = PgBulkLoader(connection)
            loader = Tier2ProfileLoader(validator, bulk_loader)
            loader.load(name, description, reader.read(input))
    except UniqueViolation as e:
        logger.error("A profile named %s already exist", name)

    logger.info("<End>")


@group.command()
def calculate_emissions(
    ctx: Context,
    profile: str = Argument(..., help="A profile name"),
    map_name: str = Argument(..., help="Name of the map to use"),
) -> None:
    """Calculate and store emissions based on a given profile"""
    logger.info("<Start>")
    config: GreenRoadConfig = ctx.obj["config"]
    url = utils.get_db_url(config)
    emission_transformer = CopertEmissionTransformer()

    engine = sqlalchemy.create_engine(url)
    with engine.connect() as producer, engine.begin() as consumer:
        calc = Tier2RoadEmissionCalculator(
            producer, SqlAlchemySource, emission_transformer
        )
        loader = RoadEmissionLoader(consumer, Tier2RoadEmissionFact, PgBulkLoader)
        calculations = calc.calculate(profile, map_name)
        loader.load(tqdm(calculations))

    logger.info("<End>")
