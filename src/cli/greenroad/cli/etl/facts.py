from typing import Optional

import pygrametl
from greenroad.cli.etl import PgCommonExpressions
from greenroad.core.postgres import PgBulkLoader
from psycopg2.sql import SQL, Identifier
from pygrametl import ConnectionWrapper
from pygrametl.tables import BulkFactTable


class PgBulkFactTable(BulkFactTable, PgCommonExpressions):
    def __init__(
        self,
        table: str,
        schema: str,
        keyrefs,
        measures,
        cw: Optional[ConnectionWrapper] = None,
    ) -> None:
        self._schema = schema
        self._table = table

        if cw is None:
            cw = pygrametl.getdefaulttargetconnection()
        if cw is None:
            raise ValueError(
                "At least one ConnectionWrapper must have been established before instantiating the class"
            )

        self._cw = cw

        super().__init__(
            name=f"{schema}.{table}",
            keyrefs=keyrefs,
            measures=measures,
            bulkloader=PgBulkLoader(cw),
            nullsubst="\\N",
        )

    @property
    def schema(self):
        return self._schema

    @property
    def table(self):
        return self._table


class GuidebookFact(PgBulkFactTable):
    def __init__(self, table: str, schema: str = "public"):
        super().__init__(
            table=table,
            schema=schema,
            keyrefs=[
                "batch_no",
                "sector_no",
                "fuel_no",
                "category_no",
                "tier_type_no",
                "table_no",
                "unit_no",
                "pollutant_no",
                "pollutant_src_no",
                "ref_no",
                "tech_no",
                "cat_size_no",
            ],
            measures=["table_row", "tier", "value", "value_lower", "value_upper"],
        )


class HotEmissionParamFact(PgBulkFactTable):
    def __init__(self, table: str = "fact_hot_emission_params", schema: str = "public"):
        super().__init__(
            table,
            schema,
            keyrefs=[
                "batch_no",
                "fuel_no",
                "compatible_fuel_no",
                "pollutant_no",
                "unit_no",
                "category_no",
                "cat_size_no",
                "tech_no",
                "eng_tech_no",
                "traffic_mode_no",
            ],
            measures=[
                "load",
                "min_speed",
                "max_speed",
                "road_slope",
                "alpha",
                "beta",
                "gamma",
                "delta",
                "epsilon",
                "zeta",
                "eta",
                "reduction_factor",
                "bio_reduction_factor",
                "value",
            ],
        )


class RoadFact(PgBulkFactTable):
    def __init__(self, table: str = "fact_road", schema: str = "public"):
        super().__init__(
            table,
            schema,
            keyrefs=["road_map_no", "road_geom_no", "class_no", "housing_area_no"],
            measures=[
                "road_id",
                "flags",
                "osm_speed_limit",
                "osm_id",
                "osm_source_id",
                "osm_target_id",
                "length",
                "source",
                "target",
                "aadt" "cost",
                "reverse_cost",
                "peak_speed",
                "off_peak_speed",
                "urban",
                "rural",
                "highway",
            ],
        )

    def up(self, cw: ConnectionWrapper) -> "RoadFact":
        query = """--sql
create table if not exists {table}(
    road_no         serial,
    road_map_no     smallint,
    road_geom_no    int      default 0,
    class_no        smallint not null,
    housing_area_no smallint default 0,
    road_id         int      not null,
    flags           smallint,
    osm_speed_limit smallint,
    osm_id          bigint,
    osm_source_id   bigint,
    osm_target_id   bigint,
    length          float8   not null,
    source          int,
    target          int,
    aadt            int,
    cost            float8,
    reverse_cost    float8,
    peak_speed      float8,
    off_peak_speed  float8,
    urban           boolean,
    rural           boolean,
    highway         boolean
);
"""
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        cw.execute(query)
        return self

    def down(self, cw: ConnectionWrapper) -> "RoadFact":
        query = """--sql
drop table if exists {table};
"""
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        cw.execute(query)
        return self

    def create_pkey(self, cw) -> "RoadFact":
        self._create_pkey(cw, ["road_no"])
        return self

    def create_source_idx(self, cw: ConnectionWrapper) -> "RoadFact":
        self._create_index(cw, ["source"])
        return self

    def create_target_idx(self, cw: ConnectionWrapper) -> "RoadFact":
        self._create_index(cw, ["target"])
        return self

    def create_road_map_no_idx(self, cw: ConnectionWrapper) -> "RoadFact":
        self._create_index(cw, ["road_map_no"])
        return self

    def create_road_map_fk(self) -> "RoadFact":
        self._create_fkey(self._cw, ["road_map_no"], "dim_road_map", ref_schema="dims")
        return self

    def create_road_segment_fk(self, cw: ConnectionWrapper) -> "RoadFact":
        self._create_fkey(
            cw,
            ["seg_no"],
            "dim_road_segment",
            ref_schema="dims",
        )
        return self

    def create_class_no_fk(self, cw: ConnectionWrapper) -> "RoadFact":
        self._create_fkey(cw, ["class_no"], "dim_segment_class", ref_schema="dims")
        return self

    def create_housing_area_no_fk(self, cw: ConnectionWrapper) -> "RoadFact":
        self._create_fkey(
            cw,
            ["housing_area_no"],
            "dim_housing_area",
            ref_schema="dims",
        )
        return self

    def drop_road_map_fk(self) -> "RoadFact":
        name = self._get_fkey_name(["road_map_no"])
        self._drop_fkey(self._cw, name)
        return self

    def drop_road_segment_fk(self, cw: ConnectionWrapper) -> "RoadFact":
        name = self._get_fkey_name(["seg_no"])
        self._drop_fkey(cw, name)
        return self

    def drop_class_no_fk(self, cw: ConnectionWrapper) -> "RoadFact":
        name = self._get_fkey_name(["class_no"])
        self._drop_fkey(cw, name)
        return self

    def drop_housing_area_no_fk(self, cw: ConnectionWrapper) -> "RoadFact":
        name = self._get_fkey_name(["housing_area_no"])
        self._drop_fkey(cw, name)
        return self

    def drop_source_idx(self, cw: ConnectionWrapper) -> "RoadFact":
        name = self._get_idx_name(["source"])
        self._drop_index(cw, name)
        return self

    def drop_target_idx(self, cw: ConnectionWrapper) -> "RoadFact":
        name = self._get_idx_name(["target"])
        self._drop_index(cw, name)
        return self

    def drop_road_map_no_idx(self, cw: ConnectionWrapper) -> "RoadFact":
        name = self._get_idx_name(["road_map_no"])
        self._drop_index(cw, name)
        return self

    def drop_fkeys(self, cw: ConnectionWrapper) -> "RoadFact":
        (
            self.drop_road_segment_fk(cw)
            .drop_class_no_fk(cw)
            .drop_housing_area_no_fk(cw)
            .drop_road_map_fk()
        )

        return self

    def create_fkeys(self, cw: ConnectionWrapper) -> "RoadFact":
        (
            self.create_road_segment_fk(cw)
            .create_class_no_fk(cw)
            .create_housing_area_no_fk(cw)
            .create_road_map_fk()
        )

        return self

    def create_idxs(self, cw: ConnectionWrapper) -> "RoadFact":
        (self.create_source_idx(cw).create_target_idx(cw).create_road_map_no_idx(cw))

        return self

    def drop_idxs(self, cw: ConnectionWrapper) -> "RoadFact":
        (self.drop_source_idx(cw).drop_target_idx(cw).drop_road_map_no_idx(cw))
        return self


class Tier1Profile(PgBulkFactTable):
    def __init__(self, table: str, schema: str):
        super().__init__(
            table,
            schema,
            keyrefs=["profile_meta_no", "category_no", "class_no", "fuel_no"],
            measures=["aadt"],
        )


class Tier2Profile(PgBulkFactTable):
    def __init__(self, table: str, schema):
        super().__init__(
            table,
            schema,
            keyrefs=[
                "profile_meta_no",
                "category_no",
                "cat_size_no",
                "tech_no",
                "fuel_no",
            ],
            measures=[
                "motorway",
                "motorway_link",
                "trunk",
                "trunk_link",
                "pprimary",
                "primary_link",
                "ssecondary",
                "secondary_link",
                "tertiary",
                "tertiary_link",
                "residential",
                "road",
                "unclassified",
            ],
        )


class Tier3Profile(PgBulkFactTable):
    def __init__(self, table: str = "profile", schema="tier3"):
        super().__init__(
            table,
            schema,
            keyrefs=[
                "profile_meta_no",
                "category_no",
                "cat_size_no",
                "tech_no",
                "fuel_no",
                "eng_tech_no",
                "eng_state_no",
            ],
            measures=[
                "motorway",
                "motorway_link",
                "trunk",
                "trunk_link",
                "pprimary",
                "primary_link",
                "ssecondary",
                "secondary_link",
                "tertiary",
                "tertiary_link",
                "residential",
                "road",
                "unclassified",
            ],
        )


class TemperatureProfile(PgBulkFactTable):
    def __init__(self, table: str = "temperature_profile", schema: str = "tier3"):
        super().__init__(
            table,
            schema,
            keyrefs=["profile_meta_no", "month_no"],
            measures=["max_temp", "min_temp", "avg_temp"],
        )


class FuelProfile(PgBulkFactTable):
    def __init__(self, table: str = "fuel_profile", schema: str = "tier3"):
        super().__init__(
            table,
            schema,
            keyrefs=["profile_meta_no", "fuel_no"],
            measures=[
                "calories",
                "hydrogen_to_carbon",
                "oxygen_to_carbon",
                "density",
                "s",
                "pb",
                "cd",
                "cu",
                "cr",
                "ni",
                "se",
                "zn",
                "hg",
                "arsenic",
            ],
        )

    def up(self, cw: ConnectionWrapper) -> "FuelProfile":
        query = """--sql
CREATE TABLE IF NOT EXISTS {table} (
    profile_meta_no    smallint,
    fuel_no            int,
    calories           real not null,
    hydrogen_to_carbon real not null,
    oxygen_to_carbon   real not null,
    density            real not null,
    s                  real not null,
    pb                 real not null,
    cd                 real not null,
    cu                 real not null,
    cr                 real not null,
    ni                 real not null,
    se                 real not null,
    zn                 real not null,
    hg                 real not null,
    arsenic            real not null
)
"""
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        cw.execute(query)
        self.drop_pkey(cw)
        self.create_pkey(cw)
        self.drop_fkeys(cw)
        self.create_fkeys(cw)
        return self

    def down(self, cw: ConnectionWrapper):
        query = "DROP TABLE IF EXISTS {table};"
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        cw.execute(query)
        return self

    def create_pkey(self, cw: ConnectionWrapper):
        self._create_pkey(cw, ["profile_meta_no", "fuel_no"])

    def drop_pkey(self, cw: ConnectionWrapper):
        self._drop_pkey(cw)

    def create_fuel_fkey(self, cw: ConnectionWrapper):
        self._create_fkey(
            cw, columns=["fuel_no"], ref_table="dim_fuel", ref_schema="dims"
        )
        return self

    def drop_fuel_fkey(self, cw: ConnectionWrapper):
        name = self._get_fkey_name(columns=["fuel_no"])
        self._drop_fkey(cw, name)

    def create_profile_meta_fkey(self, cw: ConnectionWrapper):
        self._create_fkey(cw, columns=["profile_meta_no"], ref_table="profile_meta")
        return self

    def drop_profile_meta_fkey(self, cw: ConnectionWrapper):
        name = self._get_fkey_name(["profile_meta_no"])
        self._drop_fkey(cw, name)

    def create_fkeys(self, cw: ConnectionWrapper):
        self.create_fuel_fkey(cw)
        self.create_profile_meta_fkey(cw)

    def drop_fkeys(self, cw: ConnectionWrapper):
        self.drop_fuel_fkey(cw)
        self.drop_profile_meta_fkey(cw)


class Tier3MapEmission(PgBulkFactTable, PgCommonExpressions):
    def __init__(
        self,
        table: str = "map_emission",
        schema: str = "tier3",
        cw: Optional[ConnectionWrapper] = None,
    ):
        super().__init__(
            table,
            schema,
            keyrefs=[
                "profile_meta_no",
                "seg_id",
                "category_no",
                "cat_size_no",
                "tech_no",
                "eng_tech_no",
                "eng_state_no",
                "fuel_no",
            ],
            measures=["co2"],
            cw=cw,
        )

    def up(self):
        query = """--sql
CREATE TABLE IF NOT EXISTS {table} (
    profile_meta_no smallint,
    seg_id          int,
    map_batch_no    int,
    category_no     smallint,
    cat_size_no     smallint,
    tech_no         smallint,
    eng_tech_no     smallint,
    eng_state_no    smallint,
    fuel_no         int,
    co2             double precision
);
"""
        query = SQL(query).format(table=Identifier(self.schema, self.table))
        self._cw.execute(query)
        return self

    def create_pkey(self):
        self._create_pkey(
            self._cw,
            [
                "profile_meta_no",
                "seg_id",
                "category_no",
                "cat_size_no",
                "tech_no",
                "eng_tech_no",
                "eng_state_no",
                "fuel_no",
            ],
        )
        return self
