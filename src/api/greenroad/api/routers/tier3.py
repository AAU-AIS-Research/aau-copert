from __future__ import annotations

from typing import Iterator, Optional

from fastapi import APIRouter, Depends, HTTPException, Path, Query, UploadFile, status
from fastapi.responses import StreamingResponse
from greenroad.core import utils
from greenroad.core.datasources import PostgresRoadNetworkSource
from greenroad.core.errors import ProfileLoadError, ProfileValidationError
from greenroad.core.model import ExportFormats, FuelEnergyContent, Tier
from greenroad.core.postgres import PgBulkLoader
from greenroad.core.repositories import ProfileRepo, Tier3ProfileRepo
from greenroad.core.services import (
    ColdEmissionParamDb,
    ColdMilageCorrectionDb,
    HotEmissionParamDb,
    Tier3ProfileLoader,
    Tier3ProfileReader,
    Tier3ProfileValidator,
    Tier3RoadEmissionCalculator,
    Tier3CongestionValidator,
)
from greenroad.core.streams import ParquetEmissionStream
from psycopg2.errors import UniqueViolation
from sqlalchemy.engine import Engine

from .. import dependencies
from ..model import MIME_MAP

router = APIRouter(prefix="/tier3")


@router.get("/profiles", response_model=list[str])
def get_profiles(
    profile_repo: ProfileRepo = Depends(dependencies.get_profile_repo),
) -> Iterator[str]:
    return (profile.profile_id for profile in profile_repo.get_all(Tier.TIER_3))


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
        reader = Tier3ProfileReader()
        congestion_validator = Tier3CongestionValidator()
        validator = Tier3ProfileValidator(congestion_validator)
        data = await profile.read()

        with engine.begin() as connection:
            bulk_loader = PgBulkLoader(connection)
            loader = Tier3ProfileLoader(validator, bulk_loader=bulk_loader)
            loader.load(name, description, reader.read(data))
    except (ProfileValidationError, ProfileLoadError) as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e)) from e
    except UniqueViolation as e:
        if e.diag.constraint_name == "profile_id_idx":
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Profile name already exists"
            ) from e
        else:
            raise e
    except Exception as e:
        raise e


@router.delete("/profile/{profile_name}")
def delete_emissions(
    profile_name: str,
    tier3_profile_repo: Tier3ProfileRepo = Depends(dependencies.get_tier3_profile_repo),
) -> None:
    tier3_profile_repo.delete_profile(profile_name)


@router.get("/profile/{profile_name}/map/{map_name}/emissions")
def get_emissions(
    profile_name: str,
    map_name: str,
    format: ExportFormats = ExportFormats.PARQUET,
    column_separator: str = ";",
    engine: Engine = Depends(dependencies.get_sql_engine),
    hot_param_db: HotEmissionParamDb = Depends(dependencies.get_hot_param_db),
    cold_param_db: ColdEmissionParamDb = Depends(dependencies.get_cold_param_db),
    milage_correction_db: ColdMilageCorrectionDb = Depends(
        dependencies.get_milage_correction_db
    ),
    tier3_profile_repo: Tier3ProfileRepo = Depends(dependencies.get_tier3_profile_repo),
) -> StreamingResponse:
    def stream_wrapper(engine: Engine, column_separator) -> Iterator[str | bytes]:
        profile = tier3_profile_repo.get_profile(profile_name)

        with engine.begin() as connection:
            road_network = PostgresRoadNetworkSource(connection, map_name)
            calculator = Tier3RoadEmissionCalculator(
                road_network,
                profile,
                hot_param_db,
                cold_param_db,
                milage_correction_db,
                FuelEnergyContent(),
            )
            rows = calculator.calculate()
            if format == ExportFormats.PARQUET:
                yield from ParquetEmissionStream(rows)
            elif format == ExportFormats.CSV:
                yield from utils.get_csv_stream(
                    calculator.calculate(), col_sep=column_separator
                )

    return StreamingResponse(
        stream_wrapper(engine, column_separator),
        media_type=MIME_MAP.get(format, "application/octet-stream"),
        headers={
            "Content-Disposition": f"attachment; filename=tier3_{profile_name}_{map_name}_emissions.{format.value}"
        },
    )
