from __future__ import annotations

from typing import TYPE_CHECKING

from geoalchemy2 import Geometry
from greenroad.core.model import (
    Categories,
    CategorySizes,
    EngineTechnologies,
    EuroStandards,
    FuelTypes,
    TrafficModes,
    Units,
)
from greenroad.core.postgres import PG_NAMING_CONVENTION
from sqlalchemy import (
    BOOLEAN,
    INTEGER,
    SMALLINT,
    VARCHAR,
    Column,
    Integer,
    MetaData,
    Table,
)
from sqlalchemy.dialects.postgresql import UUID

if TYPE_CHECKING:
    from typing import Any

    from sqlalchemy.engine import Connectable

DIM_META = MetaData(schema="dims", naming_convention=PG_NAMING_CONVENTION)

#########################################################################################################
# region Road Map Dimension
#########################################################################################################
DIM_ROAD_MAP = Table(
    "dim_road_map",
    DIM_META,
    Column("road_map_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("map_name", VARCHAR, index=True, unique=True, nullable=False),
    Column("routable", BOOLEAN, nullable=False),
    Column("has_geoms", BOOLEAN, nullable=False),
)
# endregion
#########################################################################################################
# region Road Geom Dimension
#########################################################################################################
def __road_geom_insert(target: Table, connection: Connectable, **kw) -> None:
    connection.execute(
        target.insert(),
        {"road_geom_no": 0, "road_name": None, "geom": "LINESTRING EMPTY"},
    )


DIM_ROAD_GEOM = Table(
    "dim_road_geom",
    DIM_META,
    Column("road_geom_no", Integer, primary_key=True, autoincrement=False),
    Column("road_name", VARCHAR, nullable=True),
    Column(
        "geom",
        Geometry(geometry_type="LINESTRING", srid=4326, spatial_index=True),
        nullable=False,
    ),
    listeners=[("after_create", __road_geom_insert)],
)
# endregion
#########################################################################################################
# region Road Class Dimension
#########################################################################################################
def __road_class_insert(target: Table, connection: Connectable, **kw):
    connection.execute(
        target.insert(),
        {"class_no": 1, "class_name": "ferry"},
        {"class_no": 3, "class_name": "rail'"},
        {"class_no": 11, "class_name": "motorway"},
        {"class_no": 12, "class_name": "motorway link"},
        {"class_no": 13, "class_name": "trunk"},
        {"class_no": 14, "class_name": "trunk link"},
        {"class_no": 15, "class_name": "primary"},
        {"class_no": 16, "class_name": "primary link"},
        {"class_no": 21, "class_name": "secondary"},
        {"class_no": 22, "class_name": "secondary link"},
        {"class_no": 31, "class_name": "tertiary"},
        {"class_no": 32, "class_name": "tertiary link"},
        {"class_no": 41, "class_name": "residential"},
        {"class_no": 42, "class_name": "road"},
        {"class_no": 43, "class_name": "unclassified"},
        {"class_no": 51, "class_name": "service"},
        {"class_no": 62, "class_name": "pedestrian"},
        {"class_no": 63, "class_name": "living street"},
        {"class_no": 71, "class_name": "track"},
        {"class_no": 72, "class_name": "path"},
        {"class_no": 81, "class_name": "cycleway"},
        {"class_no": 91, "class_name": "footway"},
        {"class_no": 92, "class_name": "steps"},
    )


DIM_ROAD_CLASS = Table(
    "dim_road_class",
    DIM_META,
    Column("class_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("class_name", VARCHAR, nullable=False),
    listeners=[("after_create", __road_class_insert)],
)
# endregion
#########################################################################################################
# region Road Context Dimension
#########################################################################################################
def __road_context_insert(target: Table, connection: Connectable, **kw):
    connection.execute(
        target.insert(),
        {"road_context_no": 0, "context_name": "unknown"},
        {"road_context_no": 1, "context_name": "urban"},
        {"road_context_no": 2, "context_name": "rural"},
        {"road_context_no": 3, "context_name": "highway"},
    )


DIM_ROAD_CONTEXT = Table(
    "dim_road_context",
    DIM_META,
    Column("road_context_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("context_name", VARCHAR, nullable=False),
    listeners=[("after_create", __road_context_insert)],
)
# endregion
#########################################################################################################
# region Category Dimension
#########################################################################################################
def __cat_size_insert(target: Table, connection: Connectable, **kw) -> None:
    data = [
        {
            "cat_size_no": i,
            "size_name": category.value,
        }
        for i, category in enumerate(CategorySizes)
    ]

    connection.execute(target.insert(), data)


DIM_CAT_SIZE = Table(
    "dim_cat_size",
    DIM_META,
    Column("cat_size_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("size_name", VARCHAR, nullable=False, index=True),
    listeners=[("after_create", __cat_size_insert)],
)
# endregion
#########################################################################################################
# region Category Dimension
#########################################################################################################
def __category_insert(target: Table, connection: Connectable, **kw) -> None:
    categories = [
        {
            "category_no": 0,
            "category_name": Categories.UNKNOWN.value,
            "abb": None,
            "dsc": None,
        },
        {
            "category_no": 1,
            "category_name": Categories.ALL_VEHICLE.value,
            "abb": None,
            "dsc": None,
        },
        {
            "category_no": 2,
            "category_name": Categories.L_CATEGORY.value,
            "abb": "l-cat",
            "dsc": "2- and 3-wheel vehicles and quadricycles",
        },
        {
            "category_no": 3,
            "category_name": Categories.PASSENGER_CAR.value,
            "abb": "passenger car",
            "dsc": "Passenger car",
        },
        {
            "category_no": 4,
            "category_name": Categories.LIGHT_COMMERCIAL_VEHICLE.value,
            "abb": "lcv",
            "dsc": "Light commercial vehicles up to 3.5t, also called 'vans'",
        },
        {
            "category_no": 5,
            "category_name": Categories.HEAVY_DUTY_VEHICLE.value,
            "abb": "hdv",
            "dsc": "Heavy-duty vehicle has a weight limit from 11,794 kg. 11,794 kg <= class 7 < 14,969 kg and class 8 >= 14,969 kg",
        },
        {
            "category_no": 6,
            "category_name": Categories.HEAVY_GOODS_VEHICLE.value,
            "abb": "hgv",
            "dsc": "A Heavy Goods Vehicle (HGV) is either a motor vehicle that has a gross weight over 3500 kg or a goods trailer with an unladen weight greater than 1020 kg.",
        },
        {
            "category_no": 7,
            "category_name": Categories.BUS.value,
            "abb": "bus",
            "dsc": "Busses",
        },
    ]
    connection.execute(target.insert(), categories)


DIM_CATEGORY = Table(
    "dim_category",
    DIM_META,
    Column("category_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("category_name", VARCHAR, nullable=False, index=True, unique=True),
    Column("abb", VARCHAR),
    Column("dsc", VARCHAR),
    listeners=[("after_create", __category_insert)],
)
# endregion
#########################################################################################################
# region Fuel Dimension
#########################################################################################################
def __fuel_insert(target: Table, connection: Connectable, **kw) -> None:
    data = [
        {"fuel_no": i, "fuel_name": fuel.value.name, "dsc": fuel.value.description}
        for i, fuel in enumerate(FuelTypes)
    ]

    connection.execute(target.insert(), data)


DIM_FUEL = Table(
    "dim_fuel",
    DIM_META,
    Column("fuel_no", INTEGER, primary_key=True, autoincrement=False),
    Column("fuel_name", VARCHAR, nullable=False, index=True, unique=True),
    Column("dsc", VARCHAR),
    listeners=[("after_create", __fuel_insert)],
)
# endregion
#########################################################################################################
# region Technology Dimension
#########################################################################################################
def __dim_technology_insert(target: Table, connection: Connectable, **kw) -> None:
    data = [
        {"tech_no": i, "tech_name": tech.value} for i, tech in enumerate(EuroStandards)
    ]

    connection.execute(target.insert(), data)


DIM_TECHNOLOGY = Table(
    "dim_technology",
    DIM_META,
    Column("tech_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("tech_name", VARCHAR, nullable=False, index=True, unique=True),
    listeners=[("after_create", __dim_technology_insert)],
)

# endregion
#########################################################################################################
# region Housing Area Dimension
#########################################################################################################
def __dim_housing_area_insert(target: Table, connection: Connectable, **kw) -> None:
    connection.execute(
        target.insert(),
        {
            "housing_area_no": 0,
            "source_id": "00000000-0000-0000-0000-000000000000",
            "change_date": 0,
            "change_time": 0,
            "area_type": "unknown",
            "area_name": "unknown",
            "geom": "POLYGON EMPTY",
            "population": None,
        },
    )


DIM_HOUSING_AREA = Table(
    "dim_housing_area",
    DIM_META,
    Column("housing_area_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("source_id", UUID, nullable=False, index=True, unique=True),
    Column("change_date", Integer, nullable=False),
    Column("change_time", Integer, nullable=False),
    Column("area_type", VARCHAR, nullable=False),
    Column("area_name", VARCHAR, nullable=False),
    Column(
        "geom",
        Geometry(geometry_type="GEOMETRY", srid=4326, spatial_index=True),
        nullable=False,
    ),
    Column("population", Integer, nullable=True),
    listeners=[("after_create", __dim_housing_area_insert)],
)
# endregion
#########################################################################################################
# region Engine Tech Dimension
#########################################################################################################
def __dim_engine_tech_insert(target: Table, connection: Connectable, **kw):
    data = [
        {"eng_tech": EngineTechnologies.UNKNOWN, "dsc": None},
        {"eng_tech": EngineTechnologies.PFI, "dsc": "Port Fuel Injection"},
        {"eng_tech": EngineTechnologies.GDI, "dsc": "Gasoline Direct Injection"},
        {"eng_tech": EngineTechnologies.EGR, "dsc": "Exhaust Gas Recirculation"},
        {"eng_tech": EngineTechnologies.SCR, "dsc": "Selective Catalytic Reduction"},
        {"eng_tech": EngineTechnologies.DPF, "dsc": "Diesel Particulate Filter"},
        {
            "eng_tech": EngineTechnologies.DPF_SW_UPDATE,
            "dsc": "Diesel Particulate Filter with software update",
        },
        {
            "eng_tech": EngineTechnologies.LNT_DPF,
            "dsc": "Lean NOx Trap and Diesel Particulate Filter",
        },
        {
            "eng_tech": EngineTechnologies.DPF_SCR,
            "dsc": "Diesel Particulate Filter and Selective Catalytic Reduction",
        },
        {
            "eng_tech": EngineTechnologies.GDI_GPF,
            "dsc": "Gasoline Direct Injection and Gasoline Particulate Filter",
        },
    ]

    for i, row in enumerate(data, 0):
        row["eng_tech_no"] = i
        row["eng_tech"] = row["eng_tech"].value

    connection.execute(target.insert(), data)


DIM_ENGINE_TECH = Table(
    "dim_engine_tech",
    DIM_META,
    Column("eng_tech_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("eng_tech", VARCHAR, nullable=False, index=True, unique=True),
    Column("dsc", VARCHAR, nullable=True),
    listeners=[("after_create", __dim_engine_tech_insert)],
)
# endregion
#########################################################################################################
# region Pollutant Dimension
#########################################################################################################
def __dim_pollutant_insert(target: Table, connection: Connectable, **kw) -> None:
    data = [
        {"pollutant_name": "unknown", "dsc": None},
        {"pollutant_name": "NMVOC", "dsc": "Non-methane volatile organic compound"},
        {
            "pollutant_name": "PM2.5",
            "dsc": "Particulate matter fine inhalable, with diameters that are generally 2.5 micrometers and smaller",
        },
        {
            "pollutant_name": "PM10",
            "dsc": "Particulate matter inhalable, with diameters that are generally 10 micrometers and smaller",
        },
        {"pollutant_name": "NOx", "dsc": "Nitric oxide and nitrogen dioxide"},
        {"pollutant_name": "CO", "dsc": "Carbon oxide"},
        {"pollutant_name": "BC", "dsc": "Black Carbon"},
        {"pollutant_name": "Pb", "dsc": "Lead emission"},
        {"pollutant_name": "NH3", "dsc": "Ammonia"},
        {"pollutant_name": "CH4", "dsc": "Methane"},
        {"pollutant_name": "N2O", "dsc": "Nitrous oxide"},
        {"pollutant_name": "CO2", "dsc": "Carbon dioxide"},
        {"pollutant_name": "VOC", "dsc": "Volatile organic compound"},
        {"pollutant_name": "energy consumption", "dsc": "Energy consumption"},
        {"pollutant_name": "SPN23", "dsc": "Solid Particle Number >23 nm"},
        {"pollutant_name": "PM", "dsc": "Particulate matter"},
        {"pollutant_name": "Cu", "dsc": "Copper"},
        {"pollutant_name": "Cr", "dsc": "Chromium"},
        {"pollutant_name": "Cd", "dsc": "Cadmium"},
        {
            "pollutant_name": "Benzo(a)pyrene",
            "dsc": "C20H12  Polycyclic Aromatic Hydrocarbon (PAH)",
        },
        {
            "pollutant_name": "Benzo(b)fluoranthene",
            "dsc": "C20H12  Polycyclic Aromatic Hydrocarbon (PAH)",
        },
        {
            "pollutant_name": "Benzo(k)fluoranthene",
            "dsc": "C20H12  Polycyclic Aromatic Hydrocarbon (PAH)",
        },
        {
            "pollutant_name": "Indeno(1,2,3-cd)pyrene",
            "dsc": "C22H12 Polycyclic Aromatic Hydrocarbon (PAH)",
        },
    ]

    for i, row in enumerate(data, 0):
        row["pollutant_no"] = i

    connection.execute(target.insert(), data)


DIM_POLLUTANT = Table(
    "dim_pollutant",
    DIM_META,
    Column("pollutant_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("pollutant_name", VARCHAR, nullable=False, index=True, unique=True),
    Column("dsc", VARCHAR, nullable=True),
    listeners=[("after_create", __dim_pollutant_insert)],
)

# endregion
#########################################################################################################
# region Unit Dimension
#########################################################################################################
def __dim_unit_insert(target: Table, connection: Connectable, **kw) -> None:
    data: list[dict[str, Any]] = [
        {"unit_name": Units.UNKNOWN},
        {"unit_name": Units.GRAM_PER_KILOMETER},
        {"unit_name": Units.GRAM_PER_KILO_WATTHOUR},
        {"unit_name": Units.MEGA_JOULE_PER_KILOMETER},
        {"unit_name": Units.PARTS_PER_KILOMETER},
        {"unit_name": Units.PARTS_PER_KILO_WATTHOUR},
    ]
    for i, row in enumerate(data):
        row["unit_no"] = i
        row["unit_name"] = row["unit_name"].value

    connection.execute(target.insert(), data)


DIM_UNIT = Table(
    "dim_unit",
    DIM_META,
    Column("unit_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("unit_name", VARCHAR, nullable=False, index=True, unique=True),
    listeners=[("after_create", __dim_unit_insert)],
)

# endregion
#########################################################################################################
# region Traffic Mode Dimension
#########################################################################################################
def __dim_traffic_mode_insert(target: Table, connection: Connectable, **kw):
    data = [
        {"traffic_mode_no": i, "traffic_mode": val.value}
        for i, val in enumerate(TrafficModes, 0)
    ]
    connection.execute(target.insert(), data)


DIM_TRAFFIC_MODE = Table(
    "dim_traffic_mode",
    DIM_META,
    Column("traffic_mode_no", SMALLINT, primary_key=True, autoincrement=False),
    Column("traffic_mode", VARCHAR, nullable=False, index=True, unique=True),
    listeners=[("after_create", __dim_traffic_mode_insert)],
)

# endregion
#########################################################################################################
