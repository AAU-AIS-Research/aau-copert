from __future__ import annotations

from enum import Enum
from typing import Any, Dict, Iterator, List, Literal, Optional, Tuple, TypeVar

from pydantic import BaseModel

from .dto import FuelBlend, MonthlyTemperature

T = TypeVar("T", bound=Enum)

############################################################################################################################################
# Config
############################################################################################################################################
class DatabaseConf(BaseModel):
    host: str
    db: str
    user: str
    password: str
    application_name: str


class ApiConf(BaseModel):
    hashIdSalt: str


class GreenRoadConfig(BaseModel):
    database: DatabaseConf
    api: ApiConf


############################################################################################################################################
# API
############################################################################################################################################
class Point(object):
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    @staticmethod
    def from_string(val: str) -> "Point":
        coords = val.split(",")

        if len(coords) != 2:
            raise ValueError("A point must consist of exactly two coordinates x,y")

        # longitude => x and Latitude => y
        try:
            x = float(coords[1])
            y = float(coords[0])
        except Exception as e:
            raise ValueError(
                "Coordinates must be in floating point format e.g. 57.6"
            ) from e

        return Point(x, y)

    @staticmethod
    def from_strings(vals: List[str]) -> List["Point"]:
        return [Point.from_string(x) for x in vals]


class Tier(Enum):
    TIER_1 = 1
    TIER_2 = 2
    TIER_3 = 3

    def __le__(self, b: "Tier"):
        return self.value <= b.value

    def __ge__(self, b: "Tier"):
        return self.value >= b.value

    def __lt__(self, b: "Tier"):
        return self.value < b.value

    def __gt__(self, b: "Tier"):
        return self.value > b.value


class ExportFormats(Enum):
    CSV = "csv"
    PARQUET = "parquet"


class Map(BaseModel):
    road_map_no: int
    map_name: str
    routable: bool
    has_geoms: bool


class Profile(BaseModel):
    profile_meta_no: int
    profile_id: str
    dsc: Optional[str]


class Category(BaseModel):
    name: str
    abbreviation: Optional[str] = None
    description: Optional[str] = None


class Fuel(BaseModel):
    name: str
    description: Optional[str] = None


class CategorySize(BaseModel):
    name: str


class EuroStandard(BaseModel):
    name: str


class EngineTech(BaseModel):
    name: str
    description: Optional[str]


class Pollutant(BaseModel):
    name: str
    description: Optional[str] = None


class Unit(BaseModel):
    name: str


class TrafficMode(BaseModel):
    name: str


class Geometry(BaseModel):
    type: Literal[
        "LineString",
        "MultiLineString",
        "MultiPoint",
        "MultiPolygon",
        "Point",
        "Polygon",
    ]
    coordinates: List[Tuple[float, float]]


class Feature(BaseModel):
    id: Optional[Any]
    type: Literal["Feature"]
    geometry: Geometry
    properties: Any


class FeatureCollection(BaseModel):
    type: Literal["FeatureCollection"]
    features: List[Feature]


class Tier1EmissionDetail(BaseModel):
    fuel_name: str
    veh_cat: str
    co: Optional[float]
    nmvoc: Optional[float]
    nox: Optional[float]
    pm2_5: Optional[float]
    n2o: Optional[float]
    nh3: Optional[float]
    pb: Optional[float]
    co2: Optional[float]
    co2_lube: Optional[float]
    co2_eq: Optional[float]
    o_phenylenepyrene: Optional[float]
    benzo_k_fluoranthene: Optional[float]
    benzo_b_fluoranthene: Optional[float]
    benzo_a_pyrene: Optional[float]


class Tier2EmissionDetail(Tier1EmissionDetail):
    size: str
    euro_norm: str


class Tier3Profile:
    def __init__(
        self,
        id: str,
        description: Optional[str],
        congestion: List[Congestion],
        vehicle_types: List[VehicleType],
        fuel_blends: List[FuelBlend],
        temperatures: List[MonthlyTemperature],
    ) -> None:
        self.__id = id
        self.__description = description
        self.__vehicle_types = vehicle_types
        self.__temperatures = temperatures

        self.__congestion_map = self.__get_congestion_map(congestion)
        self.__fuel_blend_map = self.__get_fuel_blend_map(fuel_blends)
        self.__avg_trip_length: float = 9
        self.__avg_temp: float | None = None

    @property
    def id(self) -> str:
        return self.__id

    @property
    def description(self) -> str | None:
        return self.__description

    @property
    def congestion(self) -> Iterator[Congestion]:
        for key in self.__congestion_map:
            yield self.__congestion_map[key]

    @property
    def vehicle_types(self) -> List[VehicleType]:
        return self.__vehicle_types

    @property
    def fuel_blends(self) -> Iterator[FuelBlend]:
        for key in self.__fuel_blend_map:
            yield self.__fuel_blend_map[key]

    @property
    def temperatures(self) -> List[MonthlyTemperature]:
        return self.__temperatures

    @property
    def avg_temp(self) -> float:
        if self.__avg_temp is None:
            self.__avg_temp = sum(temp.avg_temp for temp in self.temperatures) / len(
                self.temperatures
            )
        return self.__avg_temp

    @property
    def avg_trip_length(self) -> float:
        return self.__avg_trip_length

    def get_fuel_blend(self, fuel_name: str) -> FuelBlend:
        if fuel_name == FuelTypes.HYBRID_PETROL.value.name:
            fuel_name = FuelTypes.PETROL.value.name
        elif fuel_name == FuelTypes.HYBRID_DIESEL.value.name:
            fuel_name = FuelTypes.DIESEL.value.name
        elif fuel_name == FuelTypes.ELECTRICITY:
            return FuelBlend(
                name="electricity",
                energy_content=0,
                h_to_c=0,
                o_to_c=0,
                density=0,
                s=0,
                pb=0,
                cd=0,
                cu=0,
                cr=0,
                ni=0,
                se=0,
                zn=0,
                hg=0,
                arsenic=0,
            )

        return self.__fuel_blend_map[fuel_name]

    def get_congestion(self, road_class: RoadClasses) -> Congestion:
        return self.__congestion_map[road_class]

    def __get_congestion_map(
        self, congestion: List[Congestion]
    ) -> Dict[RoadClasses, Congestion]:
        return {c.road_class: c for c in congestion}

    def __get_fuel_blend_map(
        self, fuel_blends: List[FuelBlend]
    ) -> Dict[str, FuelBlend]:
        return {fuel_blend.name: fuel_blend for fuel_blend in fuel_blends}


class FuelEnergyContent:
    def __init__(self) -> None:
        self.__map: dict[str, float] = {
            FuelTypes.PETROL.value.name: 43.774,
            FuelTypes.DIESEL.value.name: 42.695,
            FuelTypes.LPG.value.name: 46.564,
            FuelTypes.CNG.value.name: 48,
            FuelTypes.BIODIESEL.value.name: 37.3,
            FuelTypes.BIOETHANOL.value.name: 28.8,
            FuelTypes.MTBE.value.name: 35.1,
            FuelTypes.ETBE.value.name: 36.2,
        }

    def get_energy_content(self, fuel: str) -> float:
        if fuel == FuelTypes.HYBRID_PETROL.value.name:
            fuel = FuelTypes.PETROL.value.name
        elif fuel == FuelTypes.HYBRID_DIESEL.value.name:
            fuel = FuelTypes.DIESEL.value.name
        elif fuel == FuelTypes.PHEV_PETROL.value.name:
            fuel = FuelTypes.PETROL.value.name
        elif fuel == FuelTypes.PHEV_DIESEL:
            fuel = FuelTypes.DIESEL.value.name

        return self.__map[fuel]


def _enum_mapper(value: str, value_map: dict[str, T]) -> T:
    map_result = value_map.get(value)
    if map_result is None:
        raise ValueError(f"{value} cannot be mapped to {T}")

    return map_result


def _case_insensitive_enum_mapper(
    value: str, enum: type[T], value_map: Optional[dict[str, T]] = None
) -> T:
    if not isinstance(value, str):
        raise ValueError(f"value argument must be of type string, {type(value)} given")
    value = value.lower()
    if value in enum._value2member_map_:
        return enum(value)

    if value_map is None:
        raise ValueError(f"{value} cannot be mapped to {T}")

    return _enum_mapper(value, value_map)


class StringComparableEnum(Enum):
    @staticmethod
    def _enum_mapper(value: str, value_map: dict[str, T]) -> T:
        map_result = value_map.get(value)
        if map_result is None:
            raise ValueError(f"{value} cannot be mapped to {T}")

        return map_result

    @staticmethod
    def _case_insensitive_enum_mapper(
        value: str, enum: type[T], value_map: Optional[dict[str, T]] = None
    ) -> T:
        if not isinstance(value, str):
            raise ValueError(
                f"value argument must be of type string, {type(value)} given"
            )
        value = value.lower()
        if value in enum._value2member_map_:
            return enum(value)

        if value_map is None:
            raise ValueError(f"{value} cannot be mapped to {T}")

        return _enum_mapper(value, value_map)

    @classmethod
    def _missing_(cls, value: str) -> Any:
        return _case_insensitive_enum_mapper(value, cls)


class OSMRoadClasses(StringComparableEnum):
    MOTORWAY = "motorway"
    MOTORWAY_LINK = "motorway link"
    TRUNK = "trunk"
    TRUNK_LINK = "trunk link"
    PRIMARY = "primary"
    PRIMARY_LINK = "primary link"
    SECONDARY = "secondary"
    SECONDARY_LINK = "secondary link"
    TERTIARY = "tertiary"
    TERTIARY_LINK = "tertiary link"
    RESIDENTIAL = "residential"
    ROAD = "road"
    UNCLASSIFIED = "unclassified"
    FERRY = "ferry"
    RAIL = "rail"
    SERVICE = "service"
    PEDESTRIAN = "pedestrian"
    LIVING_STREET = "living street"
    TRACK = "track"
    PATH = "path"
    CYCLEWAY = "cycleway"
    FOOTWAY = "footway"
    STEPS = "steps"


class RoadClasses(StringComparableEnum):
    MOTORWAY = OSMRoadClasses.MOTORWAY.value
    MOTORWAY_LINK = OSMRoadClasses.MOTORWAY_LINK.value
    TRUNK = OSMRoadClasses.TRUNK.value
    TRUNK_LINK = OSMRoadClasses.TRUNK_LINK.value
    PRIMARY = OSMRoadClasses.PRIMARY.value
    PRIMARY_LINK = OSMRoadClasses.PRIMARY_LINK.value
    SECONDARY = OSMRoadClasses.SECONDARY.value
    SECONDARY_LINK = OSMRoadClasses.SECONDARY_LINK.value
    TERTIARY = OSMRoadClasses.TERTIARY.value
    TERTIARY_LINK = OSMRoadClasses.TERTIARY_LINK.value
    RESIDENTIAL = OSMRoadClasses.RESIDENTIAL.value
    ROAD = OSMRoadClasses.ROAD.value
    UNCLASSIFIED = OSMRoadClasses.UNCLASSIFIED.value


class RoadContexts(Enum):
    UNKNOWN = "unknown"
    URBAN = "urban"
    RURAL = "rural"
    HIGHWAY = "highway"

    @classmethod
    def _missing_(cls, value: str) -> Any:
        return _case_insensitive_enum_mapper(value, cls)


class Congestion(BaseModel):
    road_class: RoadClasses
    morning_peak_aadt: int
    afternoon_peak_aadt: int
    off_peak_aadt: int
    morning_peak_speed: float
    afternoon_peak_speed: float
    off_peak_speed: float
    pc_share: float
    lcv_share: float
    hdv_share: float
    bus_share: float
    l_cat_share: float


class EmissionRoad(BaseModel):
    id: int
    clazz: RoadClasses
    context: RoadContexts
    # Length in kilometers
    length: float
    name: Optional[str] = None
    off_peak_aadt: Optional[int] = None
    morning_peak_aadt: Optional[int] = None
    afternoon_peak_aadt: Optional[int]
    off_peak_speed: Optional[float]
    morning_peak_speed: Optional[float]
    afternoon_peak_speed: Optional[float]
    pc_share: Optional[float] = None
    lcv_share: Optional[float] = None
    hdv_share: Optional[float] = None
    bus_share: Optional[float] = None
    l_cat_share: Optional[float] = None
    geom: Optional[str] = None

    # Routing
    cost: Optional[float] = None
    reverse_cost: Optional[float] = None
    source: Optional[int] = None
    target: Optional[int] = None

    # OSM
    osm_id: Optional[int] = None
    osm_source_id: Optional[int] = None
    osm_target_id: Optional[int] = None
    osm_speed_limit: Optional[int] = None
    flags: Optional[int] = None


class Categories(Enum):
    UNKNOWN = "unknown"
    PASSENGER_CAR = "passenger car"
    LIGHT_COMMERCIAL_VEHICLE = "light commercial vehicle"
    HEAVY_DUTY_VEHICLE = "heavy-duty vehicle"
    HEAVY_GOODS_VEHICLE = "heavy goods vehicle"
    BUS = "bus"
    L_CATEGORY = "l-category"
    ALL_VEHICLE = "all vehicles"

    @classmethod
    def _missing_(cls, value: str) -> Categories:
        value_map = {
            "passenger cars": Categories.PASSENGER_CAR,
            "pc": Categories.PASSENGER_CAR,
            "light commercial vehicles": Categories.LIGHT_COMMERCIAL_VEHICLE,
            "lcv": Categories.LIGHT_COMMERCIAL_VEHICLE,
            "heavy-duty vehicles": Categories.HEAVY_DUTY_VEHICLE,
            "heavy duty trucks": Categories.HEAVY_DUTY_VEHICLE,
            "hdv": Categories.HEAVY_DUTY_VEHICLE,
            "buses": Categories.BUS,
        }
        return _case_insensitive_enum_mapper(value, Categories, value_map)


class CategorySizes(Enum):
    UNKNOWN = "unknown"
    MINI = "mini"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE_SUV_EXECUTIVE = "large-suv-executive"
    TWO_STROKE = "2-stroke"
    N1_I = "n1-i"  # ≤1305 kg
    N1_II = "n1-ii"  # 1305-1760 kg
    N1_III = "n1-iii"  # >1760 kg
    GT_3_5 = ">3.5 t"
    MOPED_2_STROKE_LT_50 = "2-stroke moped < 50 cm^3"
    MOPED_4_STROKE_LT_50 = "4-stroke moped < 50 cm^3"
    MOTORCYCLE_2_STROKE_GT_50 = "2-stroke motorcycle > 50 cm^3"
    MOTORCYCLE_4_STROKE_LT_250 = "4-stroke motorcycle < 250 cm^3"
    MOTORCYCLE_4_STROKE_BETWEEN_250_AND_750 = "4-stroke motorcycle 250 - 750 cm^3"
    MOTORCYCLE_4_STROKE_GT_750 = "4-stroke motorcycle > 750 cm^3"
    MICRO_CAR = "microcar"
    ATV = "atv"

    ## CORINAIR
    HDV_LTE_7_5 = "<=7.5 t"
    HDV_BETWEEN_7_5_AND_16 = "7.5 - 16 t"
    HDV_BETWEEN_16_AND_32 = "16 - 32 t"
    HDV_GT_32 = ">32 t"
    BUS_URBAN = "urban"
    BUS_COACH = "standard coach"

    ## Artemis
    HDV_RIGID_LTE_7_5 = "rigid <=7.5 t"
    HDV_RIGID_BETWEEN_7_5_AND_12 = "rigid 7.5 - 12 t"
    HDV_RIGID_BETWEEN_12_AND_14 = "rigid 12 - 14 t"
    HDV_RIGID_BETWEEN_14_AND_20 = "rigid 14 - 20 t"
    HDV_RIGID_BETWEEN_16_AND_32 = "rigid 16 - 32 t"
    HDV_RIGID_BETWEEN_20_AND_26 = "rigid 20 - 26 t"
    HDV_RIGID_BETWEEN_26_AND_28 = "rigid 26 - 28 t"
    HDV_RIGID_BETWEEN_28_AND_32 = "rigid 28 - 32 t"
    HDV_RIGID_GT_32 = "rigid >32 t"
    HDV_ARTICULATED_BETWEEN_14_AND_20 = "articulated 14 - 20 t"
    HDV_ARTICULATED_BETWEEN_20_AND_28 = "articulated 20 - 28 t"
    HDV_ARTICULATED_BETWEEN_28_AND_34 = "articulated 28 - 34 t"
    HDV_ARTICULATED_BETWEEN_34_AND_40 = "articulated 34 - 40 t"
    HDV_ARTICULATED_BETWEEN_40_AND_50 = "articulated 40 - 50 t"
    HDV_ARTICULATED_BETWEEN_50_AND_60 = "articulated 50 - 60 t"
    BUS_COACH_STANDARD = "standard coach <=18 t"
    BUS_COACH_ARTICULATED = "articulated coach >18 t"
    BUS_URBAN_MIDI = "urban midi <=15 t"
    BUS_URBAN_STANDARD = "urban standard 15 - 18 t"
    BUS_URBAN_ARTICULATED = "urban articulated >18 t"

    @classmethod
    def _missing_(cls, value: str) -> CategorySizes:
        value_map = {
            ">3,5 t": CategorySizes.GT_3_5,
            "rigid <=7,5 t": CategorySizes.HDV_RIGID_LTE_7_5,
            "rigid 7,5 - 12 t": CategorySizes.HDV_RIGID_BETWEEN_7_5_AND_12,
            "urban buses midi <=15 t": CategorySizes.BUS_URBAN_MIDI,
            "urban buses standard 15 - 18 t": CategorySizes.BUS_URBAN_STANDARD,
            "urban buses articulated >18 t": CategorySizes.BUS_URBAN_ARTICULATED,
            "coaches standard <=18 t": CategorySizes.BUS_COACH_STANDARD,
            "coaches articulated >18 t": CategorySizes.BUS_COACH_ARTICULATED,
            "urban buses diesel hybrid": CategorySizes.BUS_URBAN,
            "urban cng buses": CategorySizes.BUS_URBAN,
            "urban biodiesel buses": CategorySizes.BUS_URBAN,
            "mopeds 2-stroke <50 cm³": CategorySizes.MOPED_2_STROKE_LT_50,
            "mopeds 4-stroke <50 cm³": CategorySizes.MOPED_4_STROKE_LT_50,
            "motorcycles 2-stroke >50 cm³": CategorySizes.MOTORCYCLE_2_STROKE_GT_50,
            "motorcycles 4-stroke <250 cm³": CategorySizes.MOTORCYCLE_4_STROKE_LT_250,
            "motorcycles 4-stroke 250 - 750 cm³": CategorySizes.MOTORCYCLE_4_STROKE_BETWEEN_250_AND_750,
            "motorcycles 4-stroke >750 cm³": CategorySizes.MOTORCYCLE_4_STROKE_GT_750,
            "quad & atvs": CategorySizes.ATV,
            "micro-car": CategorySizes.MICRO_CAR,
            "mini-cars": CategorySizes.MICRO_CAR,
            "mini cars": CategorySizes.MICRO_CAR,
        }
        return _case_insensitive_enum_mapper(value, CategorySizes, value_map)


class FuelTypes(Enum):
    value: Fuel

    UNKNOWN = Fuel(name="unknown")
    PETROL = Fuel(name="petrol")
    DIESEL = Fuel(name="diesel")
    BIODIESEL = Fuel(
        name="biodiesel", description="Biological none fossil based diesel"
    )
    BIOETHANOL = Fuel(name="bioethanol", description="Fuel based on ethyl alcohol")
    HYBRID_PETROL = Fuel(
        name="petrol hybrid",
        description="Ordinary petrol combined with a secondary energy source",
    )
    HYBRID_DIESEL = Fuel(
        name="diesel hybrid",
        description="Ordinary diesel combined with a secondary energy source",
    )
    ELECTRICITY = Fuel(name="electricity")
    CNG = Fuel(name="cng", description="Compressed natural gas")
    LNG = Fuel(name="lng", description="Liquefied natural gas")
    LPG = Fuel(name="lpg", description="Liquefied petroleum gas")
    E5 = Fuel(name="e5", description="5 percent bioethenol")
    E10 = Fuel(name="e10", description="10 percent bioethenol")
    E85 = Fuel(name="e85", description="85 percent bioethenol")

    # Bifuel engine
    PHEV_PETROL = Fuel(
        name="petrol phev",
        description="Plugin Hybrid Electric Vehicle capable of running on electricity and petrol",
    )
    PHEV_DIESEL = Fuel(
        name="phev diesel",
        description="Plugin Hybrid Electric Vehicle capable of running on electricity and diesel",
    )
    LPG_BIFUEL = Fuel(
        name="lpg bifuel", description="Liquefied petroleum gas and ordinary petroleum"
    )
    CNG_BIFUEL = Fuel(
        name="cng bifuel", description="Compressed natural gas and ordinary petroleum"
    )
    MTBE = Fuel(name="mtbe", description="Methyl tertiary-butyl ether")
    ETBE = Fuel(name="etbe", description="Ethyl tertiary-butyl ether")

    def __eq__(self, other: FuelTypes | Fuel | str) -> bool:
        if isinstance(other, str):
            return self.value.name == other
        if isinstance(other, Fuel):
            return self.value.name == other.name
        if isinstance(other, FuelTypes):
            return self.value.name == other.value.name
        raise TypeError(f"{self.__class__} cannot be compared to {type(other)}")

    def __hash__(self) -> int:
        return self.value.name.__hash__()


class EuroStandards(Enum):
    UNKNOWN = "unknown"
    CONVENTIONAL = "conventional"
    EURO_1 = "euro 1"
    EURO_2 = "euro 2"
    EURO_3 = "euro 3"
    EURO_4 = "euro 4"
    EURO_5 = "euro 5"
    EURO_6_ABC = "euro 6 a/b/c"
    EURO_6_D_TMP = "euro 6 d-temp"
    EURO_6_D = "euro 6 d"
    PRE_ECE = "pre ece"
    ECE_1500 = "ece 15/00-01"
    ECE_1502 = "ece 15/02"
    ECE_1503 = "ece 15/03"
    ECE_1504 = "ece 15/04"
    OPEN_LOOP = "open loop"
    EURO_I = "euro i"
    EURO_II = "euro ii"
    EURO_III = "euro iii"
    EURO_IV = "euro iv"
    EURO_V = "euro v"
    EURO_VI = "euro vi"
    EURO_VI_ABC = "euro vi a/b/c"
    EURO_VI_DE = "euro vi d/e"
    EEV = "eev"
    IMPROVED_CONVENTIONAL = "improved conventional"

    @classmethod
    def _missing_(cls, value: str) -> Any:
        return _case_insensitive_enum_mapper(value, EuroStandards)


GE_EURO_1 = {
    EuroStandards.EURO_1,
    EuroStandards.EURO_2,
    EuroStandards.EURO_3,
    EuroStandards.EURO_4,
    EuroStandards.EURO_5,
    EuroStandards.EURO_6_ABC,
    EuroStandards.EURO_6_D_TMP,
    EuroStandards.EURO_6_D,
}


class Pollutants(Enum):
    UNKNOWN = "unknown"
    CO = "CO"
    CO2 = "CO2"
    NOX = "NOx"
    N2O = "N2O"
    NH2 = "NH2"
    NH3 = "NH3"
    CH4 = "CH4"
    VOC = "VOC"
    NMVOC = "NMVOC"
    EC = "energy consumption"
    PM = "PM"
    SPN23 = "SPN23"

    @classmethod
    def _missing_(cls, value: str) -> Pollutants | Any:
        value_map = {
            "EC": Pollutants.EC,
            "Energy Consumption": Pollutants.EC,  # Pollutants are case sensitive
            "SPN23 [#/kWh]": Pollutants.SPN23,
            "PM Exhaust": Pollutants.PM,
            "PM Exhaust [g/kWh]": Pollutants.PM,
        }
        return _enum_mapper(value, value_map)


class Units(Enum):
    UNKNOWN = "unknown"
    GRAM_PER_KILOMETER = "g/km"
    GRAM_PER_KILO_WATTHOUR = "g/kWh"
    MEGA_JOULE_PER_KILOMETER = "MJ/km"
    PARTS_PER_KILOMETER = "#/km"
    PARTS_PER_KILO_WATTHOUR = "#/kWh"


class EngineTechnologies(Enum):
    UNKNOWN = "unknown"
    PFI = "pfi"
    GDI = "gdi"
    EGR = "egr"
    SCR = "scr"
    DPF = "dpf"
    DPF_SW_UPDATE = "dpf with s/w update"
    LNT_DPF = "lnt+dpf"
    DPF_SCR = "dpf+scr"
    GDI_GPF = "gdi+gpf"


class TrafficModes(Enum):
    UNKNOWN = "unknown"
    URBAN_PEAK = "urban peak"
    URBAN_OFF_PEAK = "urban off peak"
    RURAL = "rural"
    HIGHWAY = "highway"
    COLD = "cold"
    HOT = "hot"


class HotEmissionParameter(BaseModel):
    category: Categories
    fuel: str
    compatible_fuel: str
    size: CategorySizes
    euro_norm: EuroStandards
    engine_tech: str
    pollutant: Pollutants
    traffic_mode: str
    min_speed: int
    max_speed: int
    load: Optional[float]
    road_slope: Optional[float]
    alpha: float
    beta: float
    gamma: float
    delta: float
    epsilon: float
    zeta: float
    eta: float
    reduction_factor: float


class VehicleType(BaseModel):
    category: Categories
    fuel: str
    compatible_fuel: str
    size: CategorySizes
    euro_norm: EuroStandards
    engine_tech: str
    share: float


class ColdEmissionParameter(BaseModel):
    category: Categories
    fuel: str
    compatible_fuel: str
    size: CategorySizes
    euro_norm: EuroStandards
    pollutant: Pollutants
    alpha: float
    beta: float
    gamma: float
    min_speed: int
    max_speed: int
    min_temperature: int
    max_temperature: int


class MilageCorrectionFactor(BaseModel):
    category: Categories
    fuel: str
    size: CategorySizes
    euro_norm: EuroStandards
    pollutant: Pollutants
    cf: float


class FuelMap:
    __map = {
        "petrol": FuelTypes.PETROL,
        "petrol phev ~ petrol": FuelTypes.PETROL,
        "lpg bifuel ~ petrol": FuelTypes.PETROL,
        "cng bifuel ~ petrol": FuelTypes.PETROL,
        "diesel": FuelTypes.DIESEL,
        "diesel hybrid ~ diesel": FuelTypes.DIESEL,
        "diesel phev ~ diesel": FuelTypes.DIESEL,
        "petrol hybrid": FuelTypes.HYBRID_PETROL,
        "diesel hybrid ~ electricity": FuelTypes.ELECTRICITY,
        "petrol phev ~ electricity": FuelTypes.ELECTRICITY,
        "diesel phev ~ electricity": FuelTypes.ELECTRICITY,
        "biodiesel": FuelTypes.BIODIESEL,
        "bioethanol": FuelTypes.BIOETHANOL,
        "lpg bifuel ~ lpg": FuelTypes.LPG,
        "lpg": FuelTypes.LPG,
        "cng bifuel ~ cng": FuelTypes.CNG,
        "cng": FuelTypes.CNG,
        "electricity": FuelTypes.ELECTRICITY,
    }

    @staticmethod
    def get(name: str) -> FuelTypes:
        return FuelMap.__map.get(name.lower(), FuelTypes.UNKNOWN)


class CompatibleFuelMap:
    __map = {
        "petrol": FuelTypes.PETROL,
        "petrol phev": FuelTypes.PHEV_PETROL,
        "petrol phev ~ petrol": FuelTypes.PHEV_PETROL,
        "petrol phev ~ electricity": FuelTypes.PHEV_PETROL,
        "petrol hybrid": FuelTypes.HYBRID_PETROL,
        "diesel": FuelTypes.DIESEL,
        "diesel phev ~ diesel": FuelTypes.PHEV_DIESEL,
        "diesel phev ~ electricity": FuelTypes.PHEV_DIESEL,
        "diesel phev": FuelTypes.PHEV_DIESEL,
        "diesel hybrid": FuelTypes.HYBRID_DIESEL,
        "diesel hybrid ~ diesel": FuelTypes.HYBRID_DIESEL,
        "diesel hybrid ~ electricity": FuelTypes.HYBRID_DIESEL,
        "biodiesel": FuelTypes.BIODIESEL,
        "lpg bifuel": FuelTypes.LPG_BIFUEL,
        "lpg bifuel ~ lpg": FuelTypes.LPG_BIFUEL,
        "lpg bifuel ~ petrol": FuelTypes.LPG_BIFUEL,
        "lpg": FuelTypes.LPG,
        "cng bifuel": FuelTypes.CNG_BIFUEL,
        "cng bifuel ~ cng": FuelTypes.CNG_BIFUEL,
        "cng bifuel ~ petrol": FuelTypes.CNG_BIFUEL,
        "cng": FuelTypes.CNG,
        "e85": FuelTypes.E85,
        "electricity": FuelTypes.ELECTRICITY,
    }

    @staticmethod
    def get(name: str) -> FuelTypes:
        return CompatibleFuelMap.__map.get(name.lower(), FuelTypes.UNKNOWN)
