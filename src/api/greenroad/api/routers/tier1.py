from __future__ import annotations

from typing import Iterable, Iterator, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Path, Query, UploadFile, status
from fastapi.responses import Response, StreamingResponse
from greenroad.core import utils
from greenroad.core.datasources import SqlAlchemySource
from greenroad.core.errors import ProfileValidationError, RoadMapError
from greenroad.core.model import Feature, Point, Tier, Tier1EmissionDetail
from greenroad.core.postgres import PgBulkLoader
from greenroad.core.repositories import (
    ProfileRepo,
    RoutingRepo,
    SegmentRepo,
    Tier1ProfileRepo,
)
from greenroad.core.services import (
    Tier1CongestionValidator,
    Tier1ProfileLoader,
    Tier1ProfileReader,
    Tier1ProfileValidator,
    Tier1RoadEmissionCalculator,
)
from greenroad.core.transformers import CopertEmissionTransformer
from psycopg2.errors import UniqueViolation
from sqlalchemy.engine import Engine

from greenroad.api import dependencies

router = APIRouter(prefix="/tier1")


@router.get("/profiles", response_model=List[str])
def get_profiles(
    profile_repo: ProfileRepo = Depends(dependencies.get_profile_repo),
) -> Iterable[str]:
    return (profile.profile_id for profile in profile_repo.get_all(Tier.TIER_1))


@router.get(
    "/profile/{profile}/map/{map_name}/segment/at/{lat},{lng}", response_model=Feature
)
def get_segment(
    profile: str,
    map_name: str,
    lat: float,
    lng: float,
    segment_repo: SegmentRepo = Depends(dependencies.get_segment_repo),
) -> Feature | Response:
    try:
        data = segment_repo.get_segment_near(profile, map_name, lat, lng, Tier.TIER_1)
        return data or Response(status_code=status.HTTP_204_NO_CONTENT)
    except RoadMapError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e)) from e


@router.get(
    "/profile/{profile}/map/{map_name}/segment/{id}/detail",
    response_model=List[Tier1EmissionDetail],
)
def get_segment_detail(
    profile: str,
    map_name: str,
    id: int,
    segment_repo: SegmentRepo = Depends(dependencies.get_segment_repo),
) -> List[Tier1EmissionDetail] | Response:
    result = segment_repo.tier1_segment_detail(profile, map_name, id)
    return result or Response(status_code=status.HTTP_204_NO_CONTENT)


# Path(default=5000, ge=0, description="The amount the minimum bounding rectangle enclosing the start and end point should be buffered")
@router.get("/profile/{profile}/map/{map_name}/route", response_model=Feature)
def get_route(
    profile: str,
    map_name: str,
    point_strings: List[str] = Query(..., alias="points"),
    buffer_size: int = Query(
        default=5000,
        ge=0,
        description="The amount the minimum bounding rectangle (MBR) enclosing the start and end point should be buffered",
    ),
    routing_repo: RoutingRepo = Depends(dependencies.get_routing_repo),
) -> Feature | Response:
    try:
        points = Point.from_strings(point_strings)
    except Exception as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e)) from e
    if len(points) < 2:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "A start and end point must be supplied"
        )
    elif len(points) > 2:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Via points are not yet supported"
        )
    try:
        return routing_repo.route(
            profile, map_name, buffer_size, points[0], points[1], Tier.TIER_1
        ) or Response(status_code=status.HTTP_204_NO_CONTENT)
    except RoadMapError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e)) from e


@router.get(
    "/profile/{profile}/map/{map_name}/route/{id}/detail",
    response_model=List[Tier1EmissionDetail],
)
def get_route_detail(
    profile: str,
    map_name: str,
    id: str,
    buffer_size: int = Query(
        default=5000,
        ge=0,
        description="The amount the minimum bounding rectangle (MBR) enclosing the start and end point should be buffered",
    ),
    routing_repo: RoutingRepo = Depends(dependencies.get_routing_repo),
) -> List[Tier1EmissionDetail] | Response:
    return routing_repo.tier1_route_detail(
        profile, map_name, buffer_size, id
    ) or Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/profile/{name}")
async def post_profile(
    profile: UploadFile,
    name: str = Path(..., description="The name of the profile"),
    description: Optional[str] = Query(
        default=None,
        description="An optional description of the profile",
    ),
    engine: Engine = Depends(dependencies.get_sql_engine),
) -> None:
    try:
        reader = Tier1ProfileReader()
        congestion_validator = Tier1CongestionValidator()
        validator = Tier1ProfileValidator(congestion_validator)
        data = await profile.read()

        with engine.begin() as connection:
            bulk_loader = PgBulkLoader(connection)
            loader = Tier1ProfileLoader(validator, bulk_loader=bulk_loader)
            loader.load(name, description, reader.read(data))
    except ProfileValidationError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e)) from e
    except UniqueViolation as e:
        if e.diag.constraint_name == "profile_id_idx":
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Profile name already exists"
            ) from e
    except Exception as e:
        raise e


@router.delete("/profile/{name}")
def delete_profiles(
    name: str = Path(..., description="The name of the profile"),
    profile_repo: Tier1ProfileRepo = Depends(dependencies.get_tier1_profile_repo),
) -> None:
    profile_repo.delete_profile(name)


@router.get("/profile/{profile_name}/map/{map_name}/emissions")
def get_emissions(
    profile_name: str,
    map_name: str,
    column_separator: str = ";",
    engine: Engine = Depends(dependencies.get_sql_engine),
) -> StreamingResponse:
    def stream_wrapper(rows, column_separator) -> Iterator[str]:
        with engine.connect() as connection:
            emission_transformer = CopertEmissionTransformer()
            calc = Tier1RoadEmissionCalculator(
                connection, SqlAlchemySource, emission_transformer
            )
            calculations = calc.calculate(profile_name, map_name)
            yield from utils.get_csv_stream(calculations, rows, column_separator)

    rows = [
        "road_id",
        "category_name",
        "fuel_name",
        "class_name",
        "aadt",
        "CO",
        "NMVOC",
        "NOx",
        "N2O",
        "NH3",
        "Pb",
        "CO2_lube",
        "CO2",
        "CO2e",
        "PM2_5",
        "o_phenylenepyrene",
        "benzo_k_fluoranthene",
        "benzo_b_fluoranthene",
        "benzo_a_pyrene",
    ]

    return StreamingResponse(
        stream_wrapper(rows, column_separator),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=tier1_{profile_name}_{map_name}_emissions.csv"
        },
    )
