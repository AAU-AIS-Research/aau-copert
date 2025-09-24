from greenroad.core.schema import dim
from greenroad.core.schema.public import ROAD_FACT
from greenroad.core.postgres import PG_NAMING_CONVENTION
from sqlalchemy import (
    FLOAT,
    INTEGER,
    REAL,
    SMALLINT,
    VARCHAR,
    Column,
    ForeignKey,
    MetaData,
    Table,
    UniqueConstraint,
    CheckConstraint,
)

TIER2_META = MetaData(schema="tier2", naming_convention=PG_NAMING_CONVENTION)

PROFILE_META = Table(
    "profile_meta",
    TIER2_META,
    Column("profile_meta_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("profile_id", VARCHAR, nullable=False, index=True, unique=True),
    Column("dsc", VARCHAR, nullable=True),
)

PROFILE = Table(
    "profile",
    TIER2_META,
    Column("profile_no", INTEGER, primary_key=True),
    Column(
        "profile_meta_no",
        SMALLINT,
        ForeignKey(PROFILE_META.c.profile_meta_no),
        nullable=False,
    ),
    Column(
        "category_no",
        SMALLINT,
        ForeignKey(dim.DIM_CATEGORY.c.category_no),
        nullable=False,
    ),
    Column("fuel_no", INTEGER, ForeignKey(dim.DIM_FUEL.c.fuel_no), nullable=False),
    Column(
        "cat_size_no",
        SMALLINT,
        ForeignKey(dim.DIM_CAT_SIZE.c.cat_size_no),
        nullable=False,
    ),
    Column(
        "tech_no", SMALLINT, ForeignKey(dim.DIM_TECHNOLOGY.c.tech_no), nullable=False
    ),
    Column("share", REAL, nullable=False),
    UniqueConstraint(
        "profile_meta_no",
        "category_no",
        "fuel_no",
        "cat_size_no",
        "tech_no",
    ),
)

CONGESTION_PROFILE = Table(
    "congestion_profile",
    TIER2_META,
    Column("congestion_no", SMALLINT, primary_key=True),
    Column(
        "profile_meta_no",
        SMALLINT,
        ForeignKey(PROFILE_META.c.profile_meta_no),
        nullable=False,
    ),
    Column(
        "class_no", SMALLINT, ForeignKey(dim.DIM_ROAD_CLASS.c.class_no), nullable=False
    ),
    Column("aadt", SMALLINT, nullable=False),
    Column(
        "pc_share",
        REAL,
        CheckConstraint("pc_share BETWEEN 0 AND 1", name="pc_share"),
        nullable=False,
    ),
    Column(
        "lcv_share",
        REAL,
        CheckConstraint("lcv_share BETWEEN 0 AND 1", name="lcv_share"),
        nullable=False,
    ),
    Column(
        "hdv_share",
        REAL,
        CheckConstraint("hdv_share BETWEEN 0 AND 1", name="hdv_share"),
        nullable=False,
    ),
    Column(
        "bus_share",
        REAL,
        CheckConstraint("bus_share BETWEEN 0 AND 1", name="bus_share"),
        nullable=False,
    ),
    Column(
        "l_cat_share",
        REAL,
        CheckConstraint("l_cat_share BETWEEN 0 AND 1", name="l_cat_share"),
        nullable=False,
    ),
    CheckConstraint(
        "pc_share + lcv_share + hdv_share + bus_share + l_cat_share = 1",
        name="share_sum_check",
    ),
)


ROAD_EMISSION = Table(
    "road_emission",
    TIER2_META,
    Column("road_emission_no", INTEGER, primary_key=True, autoincrement=True),
    Column("road_no", INTEGER, ForeignKey(ROAD_FACT.c.road_no), nullable=False),
    Column(
        "road_map_no",
        SMALLINT,
        ForeignKey(dim.DIM_ROAD_MAP.c.road_map_no),
        nullable=False,
    ),
    Column(
        "category_no",
        SMALLINT,
        ForeignKey(dim.DIM_CATEGORY.c.category_no),
        nullable=False,
    ),
    Column("fuel_no", INTEGER, ForeignKey(dim.DIM_FUEL.c.fuel_no), nullable=False),
    Column(
        "profile_meta_no",
        INTEGER,
        ForeignKey(PROFILE_META.c.profile_meta_no),
        nullable=False,
    ),
    Column(
        "class_no", SMALLINT, ForeignKey(dim.DIM_ROAD_CLASS.c.class_no), nullable=False
    ),
    Column(
        "cat_size_no",
        SMALLINT,
        ForeignKey(dim.DIM_CAT_SIZE.c.cat_size_no),
        nullable=False,
    ),
    Column(
        "tech_no", SMALLINT, ForeignKey(dim.DIM_TECHNOLOGY.c.tech_no), nullable=False
    ),
    Column("road_id", INTEGER, nullable=False),
    Column("aadt", REAL, nullable=False),
    Column("co", REAL),
    Column("nmvoc", REAL),
    Column("nox", REAL),
    Column("n2o", REAL),
    Column("nh3", REAL),
    Column("pb", REAL),
    Column("co2_lube", REAL),
    Column("co2", REAL),
    Column("co2_eq", REAL),
    Column("pm2_5", FLOAT),
    Column("o_phenylenepyrene", FLOAT),
    Column("benzo_k_fluoranthene", FLOAT),
    Column("benzo_b_fluoranthene", FLOAT),
    Column("benzo_a_pyrene", FLOAT),
    UniqueConstraint(
        "road_no",
        "road_map_no",
        "profile_meta_no",
        "fuel_no",
        "category_no",
        "cat_size_no",
        "tech_no",
        "class_no",
    ),
)
