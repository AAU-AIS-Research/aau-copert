from greenroad.core.schema import dim
from greenroad.core.postgres import PG_NAMING_CONVENTION
from sqlalchemy import (
    CheckConstraint,
    FLOAT,
    REAL,
    BigInteger,
    Column,
    ForeignKey,
    INTEGER,
    MetaData,
    SMALLINT,
    Table,
)

PUBLIC_META = MetaData(schema="public", naming_convention=PG_NAMING_CONVENTION)

ROAD_FACT = Table(
    "fact_road",
    PUBLIC_META,
    Column("road_no", INTEGER, primary_key=True),
    Column(
        "road_map_no",
        SMALLINT,
        ForeignKey(dim.DIM_ROAD_MAP.c.road_map_no),
        nullable=False,
        index=True,
    ),
    Column(
        "road_geom_no",
        INTEGER,
        ForeignKey(dim.DIM_ROAD_GEOM.c.road_geom_no),
        nullable=True,
        index=True,
    ),
    Column(
        "class_no",
        SMALLINT,
        ForeignKey(dim.DIM_ROAD_CLASS.c.class_no),
        nullable=False,
    ),
    Column(
        "housing_area_no",
        SMALLINT,
        ForeignKey(
            dim.DIM_HOUSING_AREA.c.housing_area_no,
        ),
        nullable=False,
    ),
    Column(
        "road_context_no",
        SMALLINT,
        ForeignKey(dim.DIM_ROAD_CONTEXT.c.road_context_no),
        nullable=False,
    ),
    Column("road_id", INTEGER, nullable=False),
    Column("flags", SMALLINT),
    Column("osm_speed_limit", SMALLINT),
    Column("osm_id", BigInteger),
    Column("osm_source_id", BigInteger),
    Column("osm_target_id", BigInteger),
    Column("length", FLOAT, nullable=False),
    Column(
        "source",
        INTEGER,
        index=True,
    ),
    Column(
        "target",
        INTEGER,
        index=True,
    ),
    Column("cost", FLOAT),
    Column("reverse_cost", FLOAT),
    Column("off_peak_aadt", INTEGER),
    Column("morning_peak_aadt", INTEGER),
    Column("afternoon_peak_aadt", INTEGER),
    Column("off_peak_speed", REAL),
    Column("morning_peak_speed", REAL),
    Column("afternoon_peak_speed", REAL),
    Column(
        "pc_share", REAL, CheckConstraint("pc_share between 0 and 1", name="pc_share")
    ),
    Column(
        "lcv_share",
        REAL,
        CheckConstraint("lcv_share between 0 and 1", name="lcv_share"),
    ),
    Column(
        "hdv_share",
        REAL,
        CheckConstraint("hdv_share between 0 and 1", name="hdv_share"),
    ),
    Column(
        "bus_share",
        REAL,
        CheckConstraint("bus_share between 0 and 1", name="bus_share"),
    ),
    Column(
        "l_cat_share",
        REAL,
        CheckConstraint("l_cat_share between 0 and 1", name="l_cat_share"),
    ),
    CheckConstraint(
        "(abs(pc_share + lcv_share + hdv_share + bus_share + l_cat_share - 1) < 1e-6)",
        name="share_sum",
    ),
)


FACT_HOT_EMISSION_PARAMS = Table(
    "fact_hot_emission_params",
    PUBLIC_META,
    Column("hep_no", INTEGER, primary_key=True),
    Column("batch_no", INTEGER, nullable=False),
    Column("fuel_no", INTEGER, ForeignKey(dim.DIM_FUEL.c.fuel_no), nullable=False),
    Column("compatible_fuel_no", INTEGER, ForeignKey(dim.DIM_FUEL.c.fuel_no), nullable=False),
    Column("pollutant_no", INTEGER, ForeignKey(dim.DIM_POLLUTANT.c.pollutant_no), nullable=False),
    Column("unit_no", INTEGER, ForeignKey(dim.DIM_UNIT.c.unit_no), nullable=False),
    Column("category_no", SMALLINT, ForeignKey(dim.DIM_CATEGORY.c.category_no), nullable=False),
    Column("cat_size_no", SMALLINT, ForeignKey(dim.DIM_CAT_SIZE.c.cat_size_no), nullable=False),
    Column("tech_no", SMALLINT, ForeignKey(dim.DIM_TECHNOLOGY.c.tech_no), nullable=False),
    Column("eng_tech_no", SMALLINT, ForeignKey(dim.DIM_ENGINE_TECH.c.eng_tech_no), nullable=False),
    Column("traffic_mode_no", SMALLINT, ForeignKey(dim.DIM_TRAFFIC_MODE.c.traffic_mode_no), nullable=False),
    Column("min_speed", SMALLINT, nullable=True),
    Column("max_speed", SMALLINT, nullable=True),
    Column("load", REAL, nullable=True),
    Column("road_slope", FLOAT, nullable=True),
    Column("alpha", FLOAT, nullable=True),
    Column("beta", FLOAT, nullable=True),
    Column("gamma", FLOAT, nullable=True),
    Column("delta", FLOAT, nullable=True),
    Column("epsilon", FLOAT, nullable=True),
    Column("zeta", FLOAT, nullable=True),
    Column("eta", FLOAT, nullable=True),
    Column("reduction_factor", FLOAT, nullable=True),
    Column("bio_reduction_factor", FLOAT, nullable=True),
    Column("value", FLOAT, nullable=True)
)