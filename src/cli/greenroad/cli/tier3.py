from pathlib import Path
from typing import Optional

import typer
from greenroad.core import utils
from greenroad.core.datasources import PostgresRoadNetworkSource
from greenroad.core.errors import (
    ProfileLoadError,
    ProfileNotFoundError,
    ProfileValidationError,
)
from greenroad.core.model import ExportFormats
from greenroad.core.postgres import PgBulkLoader
from greenroad.core.services import (
    Tier3ProfileLoader,
    Tier3ProfileReader,
    Tier3ProfileValidator,
    Tier3RoadEmissionCalculator,
    Tier3CongestionValidator
)
from greenroad.core.streams import ParquetEmissionStream
from loguru import logger
from tqdm import tqdm
from typer import Argument, Context, Option, Typer

from . import dependencies

group = Typer(name="tier3", help="Tier 3 toolkit")


# region Profile Validation
@group.command()
def validate(input_file: Path = Argument(..., help="Path to the profile")) -> None:
    """Validates a tier 2 profile .xlsx file"""

    reader = Tier3ProfileReader()
    congestion_validator = Tier3CongestionValidator()
    validator = Tier3ProfileValidator(congestion_validator)

    try:
        sheets = reader.read(input_file)
        validator.validate(sheets)
    except Exception as e:
        typer.echo(str(e))
    else:
        typer.echo("Profile is valid")


# endregion

# region Profile Loading
@group.command()
def load(
    ctx: Context,
    name: str = Argument(..., help="A profile name"),
    input_file: Path = Argument(..., help="Path to the profile"),
    description: str = Option(None, help="A profile description"),
    # force: bool = Option(
    #     False, help="Removing any existing profile with the given name before load"
    # ),
) -> None:
    logger.info("<Start>")

    engine = dependencies.get_db_engine(ctx)

    try:
        reader = Tier3ProfileReader()
        congestion_validator = Tier3CongestionValidator()
        validator = Tier3ProfileValidator(congestion_validator)

        with engine.begin() as connection:
            bulk_loader = PgBulkLoader(connection)
            loader = Tier3ProfileLoader(validator, bulk_loader=bulk_loader)
            loader.load(name, description, reader.read(input_file))
    except (ProfileValidationError, ProfileLoadError) as e:
        logger.info(str(e))
    except Exception as e:
        logger.exception(e)
    else:
        logger.info("<End>")


# endregion

# region Emission calculation
@group.command()
def calculate_emissions(
    ctx: Context,
    profile_id: str,
    map_id: str,
    output: Optional[Path] = None,
    export_format: ExportFormats = typer.Option(ExportFormats.PARQUET, "--export"),
    column_separator: str = ";",
) -> None:
    if output is None:
        output = Path(f"tier3_{profile_id}_{map_id}_emissions.{export_format.value}")
    try:
        tier3_profile_repo = dependencies.get_tier3_profil_repo(ctx)
        engine = dependencies.get_db_engine(ctx)
        profile = tier3_profile_repo.get_profile(profile_id)

        with engine.begin() as connection:
            road_network = tqdm(PostgresRoadNetworkSource(connection, map_id))
            calculator = Tier3RoadEmissionCalculator(
                road_network,
                profile,
                dependencies.get_hot_param_db(ctx),
                dependencies.get_cold_param_db(),
                dependencies.get_milage_correction_db(),
                dependencies.get_fuel_energy_content(),
            )
            rows = calculator.calculate()
            if format == ExportFormats.PARQUET:
                stream = ParquetEmissionStream(rows)
                with output.open("wb") as f:
                    for row in stream:
                        f.write(row)
            elif format == ExportFormats.CSV:
                stream = utils.get_csv_stream(
                    calculator.calculate(), col_sep=column_separator
                )
                with output.open("wt") as f:
                    for row in stream:
                        f.write(row)

    except ProfileNotFoundError as e:
        typer.echo(str(e))


# endregion
