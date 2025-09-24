from io import BytesIO

from fastapi import APIRouter, Depends, Path, UploadFile, HTTPException, status
from greenroad.core.datasources import CsvMapSource, ExcelMapSource, OSM2POMapSource
from greenroad.core.postgres import PgBulkLoader
from greenroad.core.repositories import RoadMapRepo
from greenroad.core.services import MapLoader, DefaultEmissionRoadValidator
from greenroad.core.typing import MapDataSource
from greenroad.core.errors import RoadMapError
from sqlalchemy.engine import Engine, Connectable
from psycopg2.errors import UniqueViolation

from .. import dependencies
from ..dto import MapDto

router = APIRouter(prefix="/map")


def __load(connection: Connectable, source: MapDataSource) -> None:
    bulk_loader = PgBulkLoader(connection)
    emission_road_validator = DefaultEmissionRoadValidator()
    loader = MapLoader(bulk_loader, emission_road_validator)

    try:
        loader.load(source)
    except UniqueViolation as e:
        if e.diag.constraint_name == "map_name_idx":
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Map name already exists"
            ) from e
    except RoadMapError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e)) from e


@router.post("/osm2po/{name}")
async def post_osm2po_map(
    road_map: UploadFile,
    name: str = Path(..., description="The name of the map"),
    engine: Engine = Depends(dependencies.get_sql_engine),
) -> None:
    with engine.begin() as connection:
        source = OSM2POMapSource(road_map.file, name, connection)
        __load(connection, source)


@router.post("/excel/{name}")
async def post_excel_map(
    road_map: UploadFile,
    name: str = Path(..., description="The name of the map"),
    engine: Engine = Depends(dependencies.get_sql_engine),
) -> None:
    data = BytesIO(await road_map.read())
    source = ExcelMapSource(data, name, has_geometries=False, routable=False)

    with engine.begin() as connection:
        __load(connection, source)


@router.post("/csv/{name}")
async def post_csv_map(
    road_map: UploadFile,
    name: str = Path(..., description="The name of the map"),
    engine: Engine = Depends(dependencies.get_sql_engine),
) -> None:
    def to_stream(file: UploadFile):
        while True:
            line = file.file.readline()
            if line == b"":
                break
            yield line.decode("utf-8")

    source = CsvMapSource(to_stream(road_map), name)
    with engine.begin() as connection:
        __load(connection, source)


@router.delete("/{name}")
async def delete_map(
    name: str = Path(..., description="The name of the map"),
    road_map_repo: RoadMapRepo = Depends(dependencies.get_road_map_repo),
) -> None:
    road_map_repo.delete_map(name)


@router.get("/list", response_model=list[MapDto])
async def get_map_list(
    road_map_repo: RoadMapRepo = Depends(dependencies.get_road_map_repo),
):
    return road_map_repo.get_all_maps()
