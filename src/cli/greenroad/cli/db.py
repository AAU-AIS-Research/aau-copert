import sys
from pathlib import Path

import psycopg2
import sqlalchemy
import typer
from greenroad.cli.etl.flows import area, guidebook, hep
from greenroad.core import schema, utils
from greenroad.core.datasources import OSM2POMapSource
from greenroad.core.model import GreenRoadConfig
from greenroad.core.postgres import PgBulkLoader
from greenroad.core.services import MapLoader, DefaultEmissionRoadValidator
from loguru import logger
from pygrametl import ConnectionWrapper
from sqlalchemy.engine import Engine
from typer import CallbackParam, Context, Option, Typer

logger.remove()
logger.add(sys.stdout, level="INFO")

group = Typer(name="db", help="Database toolkit")


def __get_engine(ctx: Context) -> Engine:
    config: GreenRoadConfig = ctx.obj["config"]
    url = utils.get_db_url(config)
    return sqlalchemy.create_engine(url)


@group.command(help="Initializes the database model")
def up(ctx: Context) -> None:
    logger.info("<START>")

    try:
        with __get_engine(ctx).begin() as connection:
            schema.up(connection)
    except Exception as e:
        logger.exception(e)
    else:
        logger.info("<END>")


@group.command(help="Terminates the database model")
def down(ctx: Context) -> None:
    config: GreenRoadConfig = ctx.obj["config"]
    host = config.database.host

    typer.confirm(
        f"This will take down all GreenRoad tables and views on {host}, do you want to continue?",
        abort=True,
    )
    logger.info("<START>")

    try:
        with __get_engine(ctx).begin() as connection:
            schema.down(connection)
    except Exception as e:
        logger.exception(e)
    else:
        logger.info("<END>")


@group.command(help="Loads EMEP/EEA guidebook data (csv format)")
def load_guidebook(
    ctx: Context, input: Path, force: bool = False, verbose: bool = False
) -> None:
    if verbose:
        logger.remove()
        logger.add(sys.stdout, level="DEBUG")

    logger.info("<Start>")

    dsn = utils.get_psycopg_dsn(ctx.obj.get("config"))
    conn = psycopg2.connect(dsn)

    with conn:
        cw = ConnectionWrapper(conn)
        guidebook.process(input, force, cw)

    conn.close()
    logger.info("<End>")


def __post_link_table_process(ctx: Context, param: CallbackParam, value) -> str:
    if value is None:
        path = ctx.params.get("link_file")
        if not isinstance(path, (str, Path)):
            raise ValueError("link-file of incorrect type")
        link_file = Path(path)
        return link_file.stem
    return value


@group.command()
def load_osm2po_map(
    ctx: Context,
    link_file: Path,
    map_name: str,
    link_table: str = Option(
        None,
        callback=__post_link_table_process,
        help="The name of the link table e.g. 'osm_2po_4pgr'",
    ),
    force: bool = Option(
        False,
        help="Use this flag if a map with the same name should be overwritten",
    ),
) -> None:
    """
    Loads an OSM2PO SQL output file.
    LINK_FILE should be the path to a .sql file produced by OSM2PO e.g. 'path/to/osm_2po_4pgr.sql'
    """
    engine = __get_engine(ctx)
    with engine.connect() as connection:
        source = OSM2POMapSource(
            link_file, map_name, connection, osm2po_table=link_table
        )
        emission_road_validator = DefaultEmissionRoadValidator()
        map_loader = MapLoader(PgBulkLoader(connection), emission_road_validator)
        map_loader.load(source)


@group.command()
def load_hep(ctx: Context, input: Path, force: bool = False) -> None:
    """
    Loads hot emission factor parameters from a given Excel file.
    """
    dsn = utils.get_psycopg_dsn(ctx.obj["config"])
    conn = psycopg2.connect(dsn)
    cw = ConnectionWrapper(conn)
    hep.process(input, cw, force)
    cw.close()


@group.command()
def load_housing_areas(
    ctx: Context,
    input: Path,
    force: bool = False,
    skip_post: bool = False,
    min_city_pop: int = 50,
    highway_classes: list[str] = Option(
        ["motorway", "motorway link", "trunk", "trunk link"],
        help="The osm classes to consider a highway",
    ),
) -> None:
    """
    Loads a GeoJSON file fetched from https://api.dataforsyningen.dk/steder?hovedtype=Bebyggelse&format=geojson...
    """
    dsn = utils.get_psycopg_dsn(ctx.obj["config"])
    conn = psycopg2.connect(dsn)
    cw = ConnectionWrapper(conn)
    area.process(input, cw, list(highway_classes), min_city_pop, force, skip_post)
    cw.close()
