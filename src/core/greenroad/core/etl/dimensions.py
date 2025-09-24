from typing import List, Optional, Sequence

from greenroad.core import postgres
from greenroad.core.etl.extensions import SqlAlchemyBulkDimension
from greenroad.core.schema import dim, tier1, tier2, tier3
from greenroad.core.typing import BulkLoader
from pygrametl import ConnectionWrapper
from sqlalchemy import Table


class CommonBulkDim(SqlAlchemyBulkDimension):
    def __init__(
        self,
        table: Table,
        bulkloader: BulkLoader,
        attributes: Optional[List[str]] = None,
        lookupatts: Sequence[str] = (),
        idfinder=None,
        defaultidvalue=None,
        rowexpander=None,
        cachefullrows=False,
        fieldsep="\t",
        rowsep="\n",
        tempdest=None,
        bulksize=500000,
        usefilename=False,
        dependson=(),
        targetconnection: Optional[ConnectionWrapper] = None,
    ):
        super().__init__(
            table=table,
            bulkloader=bulkloader,
            attributes=attributes,
            lookupatts=lookupatts,
            idfinder=idfinder,
            defaultidvalue=defaultidvalue,
            rowexpander=rowexpander,
            cachefullrows=cachefullrows,
            fieldsep=fieldsep,
            rowsep=rowsep,
            nullsubst="\\N",
            tempdest=tempdest,
            bulksize=bulksize,
            usefilename=usefilename,
            strconverter=postgres.str_converter,
            encoding="utf-8",
            dependson=dependson,
            targetconnection=targetconnection,
        )


class RoadGeomDimension(CommonBulkDim):
    def __init__(
        self,
        bulkloader: BulkLoader,
        cw: Optional[ConnectionWrapper] = None,
    ):
        super().__init__(
            table=dim.DIM_ROAD_GEOM,
            lookupatts=["geom"],
            bulkloader=bulkloader,
            targetconnection=cw,
        )


class RoadMapDimension(CommonBulkDim):
    def __init__(
        self,
        bulkloader: BulkLoader,
        cw: Optional[ConnectionWrapper] = None,
    ):
        super().__init__(
            table=dim.DIM_ROAD_MAP,
            bulkloader=bulkloader,
            lookupatts=["map_name"],
            targetconnection=cw,
        )


class RoadClassDim(CommonBulkDim):
    def __init__(
        self,
        bulkloader: BulkLoader,
        cw: Optional[ConnectionWrapper] = None,
    ):
        super().__init__(
            table=dim.DIM_ROAD_CLASS, bulkloader=bulkloader, targetconnection=cw
        )


class RoadContextDim(CommonBulkDim):
    def __init__(
        self,
        bulkloader: BulkLoader,
        cw: Optional[ConnectionWrapper] = None,
    ):
        super().__init__(
            table=dim.DIM_ROAD_CONTEXT, bulkloader=bulkloader, targetconnection=cw
        )


class CatSizeDim(CommonBulkDim):
    def __init__(self, bulkloader: BulkLoader) -> None:
        super().__init__(table=dim.DIM_CAT_SIZE, bulkloader=bulkloader)


class CategoryDim(CommonBulkDim):
    def __init__(self, bulkloader: BulkLoader) -> None:
        super().__init__(
            table=dim.DIM_CATEGORY, bulkloader=bulkloader, lookupatts=["category_name"]
        )


class HousingAreaDimension(SqlAlchemyBulkDimension):
    def __init__(self, bulkloader: BulkLoader, cw: Optional[ConnectionWrapper]) -> None:
        super().__init__(
            table=dim.DIM_HOUSING_AREA, bulkloader=bulkloader, targetconnection=cw
        )


class FuelDim(SqlAlchemyBulkDimension):
    def __init__(self, bulkloader: BulkLoader) -> None:
        super().__init__(
            table=dim.DIM_FUEL, lookupatts=["fuel_name"], bulkloader=bulkloader
        )


class TechnologyDim(SqlAlchemyBulkDimension):
    def __init__(
        self,
        bulkloader: BulkLoader,
    ):
        super().__init__(
            table=dim.DIM_TECHNOLOGY,
            bulkloader=bulkloader,
        )


class EngineTechDim(SqlAlchemyBulkDimension):
    def __init__(
        self,
        bulkloader: BulkLoader,
    ):
        super().__init__(
            table=dim.DIM_ENGINE_TECH, bulkloader=bulkloader, lookupatts=["eng_tech"]
        )


class ProfileMeta(CommonBulkDim):
    def __init__(
        self,
        table: Table,
        bulkloader: BulkLoader,
    ):
        super().__init__(
            table=table,
            lookupatts=["profile_id"],
            bulkloader=bulkloader,
        )


class Tier1ProfileMeta(ProfileMeta):
    def __init__(
        self,
        bulkloader: BulkLoader,
    ):
        super().__init__(table=tier1.PROFILE_META, bulkloader=bulkloader)


class Tier2ProfileMeta(ProfileMeta):
    def __init__(
        self,
        bulkloader: BulkLoader,
    ):
        super().__init__(table=tier2.PROFILE_META, bulkloader=bulkloader)


class Tier3ProfileMeta(ProfileMeta):
    def __init__(
        self,
        bulkloader: BulkLoader,
    ):
        super().__init__(table=tier3.PROFILE_META, bulkloader=bulkloader)
