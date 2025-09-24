from greenroad.core.postgres import PG_NAMING_CONVENTION
from greenroad.core.schema import dim
from sqlalchemy import (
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

TIER3_META = MetaData(schema="tier3", naming_convention=PG_NAMING_CONVENTION)

PROFILE_META = Table(
    "profile_meta",
    TIER3_META,
    Column("profile_meta_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("profile_id", VARCHAR, nullable=False, index=True, unique=True),
    Column("dsc", VARCHAR, nullable=True),
)

PROFILE = Table(
    "profile",
    TIER3_META,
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
    Column("compatible_fuel_no", INTEGER, ForeignKey(dim.DIM_FUEL.c.fuel_no), nullable=False),
    Column(
        "cat_size_no",
        SMALLINT,
        ForeignKey(dim.DIM_CAT_SIZE.c.cat_size_no),
        nullable=False,
    ),
    Column(
        "tech_no", SMALLINT, ForeignKey(dim.DIM_TECHNOLOGY.c.tech_no), nullable=False
    ),
    Column("eng_tech_no", SMALLINT, ForeignKey(dim.DIM_ENGINE_TECH.c.eng_tech_no)),
    Column(
        "share",
        REAL,
        CheckConstraint("share BETWEEN 0 AND 1", name="share"),
        nullable=False,
    ),
    UniqueConstraint(
        "profile_meta_no",
        "category_no",
        "fuel_no",
        "compatible_fuel_no",
        "cat_size_no",
        "tech_no",
        "eng_tech_no",
    ),
)

CONGESTION_PROFILE = Table(
    "congestion_profile",
    TIER3_META,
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
    Column("morning_peak_aadt", SMALLINT, nullable=False),
    Column("afternoon_peak_aadt", SMALLINT, nullable=False),
    Column("off_peak_aadt", SMALLINT, nullable=False),
    Column("morning_peak_speed", REAL, nullable=False),
    Column("afternoon_peak_speed", REAL, nullable=False),
    Column("off_peak_speed", REAL, nullable=False),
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

TEMPERATURE_PROFILE = Table(
    "temperature_profile",
    TIER3_META,
    Column("temp_profile_no", SMALLINT, primary_key=True),
    Column(
        "profile_meta_no",
        SMALLINT,
        ForeignKey(PROFILE_META.c.profile_meta_no),
        nullable=False,
    ),
    Column(
        "month_no",
        SMALLINT,
        CheckConstraint("month_no between 1 and 12", name="month_no"),
        nullable=False,
    ),
    Column(
        "max_temp",
        REAL,
        CheckConstraint("max_temp between -89.2 and 56.7", name="max_temp"),
        nullable=False,
    ),
    Column(
        "min_temp",
        REAL,
        CheckConstraint("min_temp between -89.2 and 56.7", name="min_temp"),
        nullable=False,
    ),
    Column(
        "avg_temp",
        REAL,
        CheckConstraint("avg_temp between -89.2 and 56.7", name="avg_temp"),
        nullable=False,
    ),
    UniqueConstraint("profile_meta_no", "month_no"),
)


FUEL_PROFILE = Table(
    "fuel_profile",
    TIER3_META,
    Column("fuel_profile_no", SMALLINT, primary_key=True),
    Column(
        "profile_meta_no",
        SMALLINT,
        ForeignKey(PROFILE_META.c.profile_meta_no),
        nullable=False,
    ),
    Column("fuel_no", INTEGER, ForeignKey(dim.DIM_FUEL.c.fuel_no), nullable=False),
    Column("energy_content", REAL, nullable=False),
    Column("h_to_c", REAL, nullable=False),
    Column("o_to_c", REAL, nullable=False),
    Column("density", REAL, nullable=False),
    Column("s", REAL, nullable=False),
    Column("pb", REAL, nullable=False),
    Column("cd", REAL, nullable=False),
    Column("cu", REAL, nullable=False),
    Column("cr", REAL, nullable=False),
    Column("ni", REAL, nullable=False),
    Column("se", REAL, nullable=False),
    Column("zn", REAL, nullable=False),
    Column("hg", REAL, nullable=False),
    Column("arsenic", REAL, nullable=False),
    UniqueConstraint("profile_meta_no", "fuel_no"),
)
