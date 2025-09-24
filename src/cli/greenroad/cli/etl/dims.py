from typing import Any, Dict, List, Optional

import pygrametl
from greenroad.cli import etl
from greenroad.cli.etl import PgCommonExpressions
from greenroad.core.postgres import PgBulkLoader
from psycopg2.sql import SQL, Identifier
from pygrametl import ConnectionWrapper
from pygrametl.tables import BulkDimension, TypeOneSlowlyChangingDimension


class PgBulkDimension(BulkDimension, PgCommonExpressions):
    def __init__(
        self,
        table: str,
        schema: str,
        key: str,
        attributes: List[str],
        lookupatts: List[str],
        rowexpander=None,
        cw: Optional[ConnectionWrapper] = None,
    ):
        if cw is None:
            cw = pygrametl.getdefaulttargetconnection()
        if cw is None:
            raise ValueError(
                "At least one ConnectionWrapper must have been established before instantiating the class"
            )
        self._cw = cw

        super().__init__(
            name=f"{schema}.{table}",
            key=key,
            attributes=attributes,
            lookupatts=lookupatts,
            bulkloader=PgBulkLoader(self._cw),
            strconverter=etl.pg_str_converter,  # type: ignore # Custom row separetors are not allowed in PostreSQL
            nullsubst="\\N",
            rowexpander=rowexpander,
            encoding="utf-8",
        )
        self._schema = schema
        self._table = table

    @property
    def schema(self):
        return self._schema

    @property
    def table(self):
        return self._table


class FuelDim(PgBulkDimension):
    def __init__(self, table: str = "dim_fuel", schema: str = "dims"):
        super().__init__(
            schema=schema,
            table=table,
            key="fuel_no",
            attributes=["fuel_name", "dsc"],
            lookupatts=["fuel_name"],
        )


class SectorDim(PgBulkDimension):
    def __init__(self, table: str, schema: str = "dims"):
        super().__init__(
            table=table,
            schema=schema,
            key="sector_no",
            attributes=["sector_name"],
            lookupatts=["sector_name"],
        )


class CategoryDim(TypeOneSlowlyChangingDimension):
    def __init__(
        self,
        table: str = "dim_category",
        schema: str = "dims",
        cw: Optional[ConnectionWrapper] = None,
    ):
        super().__init__(
            name=f"{schema}.{table}",
            key="category_no",
            attributes=["category_name", "abb", "dsc"],
            lookupatts=["category_name"],
            type1atts=["abb", "dsc"],
            prefill=True,
            targetconnection=cw,
        )


class TierTypeDim(PgBulkDimension):
    def __init__(self, table, schema: str = "dims"):
        super().__init__(
            table=table,
            schema=schema,
            key="type_no",
            attributes=["type_name"],
            lookupatts=["type_name"],
        )


class TableDim(PgBulkDimension):
    def __init__(self, table, schema: str = "dims"):
        super().__init__(
            table=table,
            schema=schema,
            key="table_no",
            attributes=["table_name"],
            lookupatts=["table_name"],
        )


class UnitDim(PgBulkDimension):
    def __init__(self, table: str = "dim_unit", schema: str = "dims"):
        super().__init__(
            table=table,
            schema=schema,
            key="unit_no",
            attributes=["unit_name"],
            lookupatts=["unit_name"],
        )


class PollutantDim(PgBulkDimension):
    def __init__(self, table: str = "dim_pollutant", schema: str = "dims"):
        super().__init__(
            table=table,
            schema=schema,
            key="pollutant_no",
            attributes=["pollutant_name", "dsc"],
            lookupatts=["pollutant_name"],
        )


class ReferenceDim(PgBulkDimension):
    def __init__(self, table, schema: str = "dims"):
        super().__init__(
            table=table,
            schema=schema,
            key="ref_no",
            attributes=["ref_name"],
            lookupatts=["ref_name"],
        )


class PollutantSourceDim(PgBulkDimension):
    def __init__(self, table: str, schema: str = "dims"):
        super().__init__(
            schema=schema,
            table=table,
            key="src_no",
            attributes=["src_name", "dsc"],
            lookupatts=["src_name"],
            rowexpander=self.expand,
        )

    def expand(self, row: Dict[str, Any], mapping):
        col = mapping["dsc"]
        row[col] = row.get(col)

        return row


class TechnologyDim(PgBulkDimension):
    def __init__(self, table: str = "dim_technology", schema: str = "dims"):
        super().__init__(table, schema, "tech_no", ["tech_name"], ["tech_name"])


class CatSizeDim(PgBulkDimension):
    def __init__(self, table: str = "dim_cat_size", schema: str = "dims"):
        super().__init__(table, schema, "cat_size_no", ["size_name"], ["size_name"])


class EngineTechDim(PgBulkDimension):
    def __init__(self, table: str = "dim_engine_tech", schema: str = "dims"):
        super().__init__(
            table,
            schema,
            key="eng_tech_no",
            attributes=["eng_tech"],
            lookupatts=["eng_tech"],
        )


class EngineStateDim(PgBulkDimension):
    def __init__(self, table: str = "dim_engine_state", schema: str = "dims"):
        super().__init__(
            table,
            schema,
            key="eng_state_no",
            attributes=["state_name"],
            lookupatts=["state_name"],
        )


class TrafficModeDim(PgBulkDimension):
    def __init__(self, table: str = "dim_traffic_mode", schema: str = "dims"):
        super().__init__(
            table,
            schema,
            key="traffic_mode_no",
            attributes=["traffic_mode"],
            lookupatts=["traffic_mode"],
        )


class HousingAreaDimension(PgBulkDimension):
    def __init__(self, table: str = "dim_housing_area", schema: str = "dims"):
        super().__init__(
            table,
            schema,
            key="housing_area_no",
            attributes=[
                "source_id",
                "change_date",
                "change_time",
                "area_type",
                "area_name",
                "geom",
                "population",
            ],
            lookupatts=["source_id"],
        )

    def up(self, cw: ConnectionWrapper):
        query = """--sql
create table {table}(
    housing_area_no smallint primary key,
    source_id       uuid                     not null,
    change_date     int                      not null,
    change_time     int                      not null,
    area_type       varchar                  not null,
    area_name       varchar                  not null,
    geom            geometry(Geometry, 4326) not null,
    population      int
);
"""
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        cw.execute(query)
        self.create_idxs(cw)

    def down(self, cw: ConnectionWrapper):
        query = "DROP TABLE {table};"
        query = SQL(query).format(table=Identifier(self.schema, self.table))

    def create_unique_source_id_idx(self, cw: ConnectionWrapper):
        self._create_index(cw, ["source_id"], unique=True)

    def create_geom_idx(self, cw: ConnectionWrapper):
        self._create_index(cw, ["geom"], method="gist")

    def create_idxs(self, cw: ConnectionWrapper):
        self.create_unique_source_id_idx(cw)
        self.create_geom_idx(cw)

    def drop_unique_source_id_idx(self, cw: ConnectionWrapper):
        name = self._get_idx_name(["source_id"])
        self._drop_index(cw, name)

    def drop_geom_idx(self, cw: ConnectionWrapper):
        name = self._get_idx_name(["geom"])
        self._drop_index(cw, name)

    def drop_idxs(self, cw: ConnectionWrapper):
        self.drop_unique_source_id_idx(cw)
        self.drop_geom_idx(cw)


class RoadGeomDimension(PgBulkDimension):
    def __init__(self, table: str = "dim_road_geom", schema: str = "dims"):
        super().__init__(
            table,
            schema,
            key="road_no",
            attributes=["batch_no", "osm_name", "geom_way"],
            lookupatts=["geom_way"],
        )

    def up(self, cw: ConnectionWrapper) -> "RoadGeomDimension":
        query = """--sql
create table {table}(
    road_geom_no serial,
    road_id      int                        not null,
    osm_name     varchar,
    geom         geometry(LineString, 4326) not null
);
"""
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        cw.execute(query)
        return self

    def down(self, cw: ConnectionWrapper) -> "RoadGeomDimension":
        query = "DROP TABLE IF EXISTS {table};"
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        cw.execute(query)
        return self

    def create_pkey(self, cw: ConnectionWrapper) -> "RoadGeomDimension":
        self._create_pkey(cw, ["road_no"])
        return self

    def create_geom_way_idx(self, cw: ConnectionWrapper) -> "RoadGeomDimension":
        self._create_index(cw, ["geom_way"], method="gist")
        return self

    def create_idxs(self, cw: ConnectionWrapper) -> "RoadGeomDimension":
        self.create_geom_way_idx(cw)
        return self

    def drop_pkey(self, cw: ConnectionWrapper) -> "RoadGeomDimension":
        self._drop_pkey(cw)
        return self

    def drop_geom_way_idx(self, cw: ConnectionWrapper) -> "RoadGeomDimension":
        name = self._get_idx_name(["geom_way"])
        self._drop_index(cw, name)
        return self

    def drop_idxs(self, cw: ConnectionWrapper) -> "RoadGeomDimension":
        self.drop_geom_way_idx(cw)
        return self


class ProfileMeta(PgBulkDimension):
    def __init__(self, schema: str, table: str = "profile_meta"):
        super().__init__(
            table, schema, "profile_meta_no", ["profile_id", "dsc"], ["profile_id"]
        )
