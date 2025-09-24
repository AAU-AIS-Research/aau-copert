import re

from greenroad.core.model import (
    Category,
    CategorySizes,
    EngineTech,
    Fuel,
    Pollutant,
    TrafficMode,
    Unit,
)

ROAD_CLASSES = [
    "motorway",
    "motorway link",
    "trunk",
    "trunk link",
    "primary",
    "primary link",
    "secondary",
    "secondary link",
    "tertiary",
    "tertiary link",
    "residential",
    "road",
    "unclassified",
]

ROAD_CONTEXTS = ["urban", "rural", "highway"]

NONE_STR_PATTERN = re.compile("^$|na|n/a", re.IGNORECASE)


################################################################################################
# region Vehicle Categories
################################################################################################
PASSENGER_CAR = Category(
    name="passenger car", abbreviation="pc", description="Passenger car"
)
LIGHT_COMMERCIAL_VEHICLE = Category(
    name="light commercial vehicle",
    abbreviation="lcv",
    description="Light commercial vehicles up to 3.5t, also called 'vans'",
)
HEAVY_DUTY_VEHICLE = Category(
    name="heavy-duty vehicle",
    abbreviation="hdv",
    description="Heavy-duty vehicle has a weight limit from 11,794 kg. 11,794 kg <= class 7 < 14,969 kg and class 8 >= 14,969 kg",
)
HEAVY_GOODS_VEHICLE = Category(
    name="heavy goods vehicle",
    abbreviation="hgv",
    description="A Heavy Goods Vehicle (HGV) is either a motor vehicle that has a gross weight over 3500 kg or a goods trailer with an unladen weight greater than 1020 kg.",
)
BUS = Category(name="bus", abbreviation="bus", description="Busses")
L_CATEGORY = Category(
    name="l-category",
    abbreviation="l-cat",
    description="2- and 3-wheel vehicles and quadricycles",
)
ALL_VEHICLE = Category(name="all vehicles")
UNKNOWN_CATEGORY = Category(name="unknown")

# endregion
################################################################################################
# region Fuel Types
################################################################################################
PETROL = Fuel(name="petrol")
DIESEL = Fuel(name="diesel")
BIODIESEL = Fuel(name="biodiesel", description="Biological none fossil based diesel")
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
UNKNOWN_FUEL = Fuel(name="unknown")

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
# endregion
################################################################################################
# region Engine Tech
################################################################################################
UNKNOWN_ENGINE_TECH = EngineTech(name="unknown", description=None)
GDI = EngineTech(name="gdi", description="Gasoline Direct Injection")
PFI = EngineTech(name="pfi", description="Port Fuel Injection")
GDI_GPF = EngineTech(
    name="gdi+gpf",
    description="Gasoline Direct Injection and Gasoline Particulate Filter",
)
DPF = EngineTech(name="dpf", description="Diesel Particulate Filter")
DPF_SW_UPDATE = EngineTech(
    name="dpf with s/w update",
    description="Diesel Particulate Filter with software update",
)
DPF_SCR = EngineTech(
    name="dpf+scr",
    description="Diesel Particulate Filter and Selective Catalytic Reduction",
)
EGR = EngineTech(name="egr", description="Exhaust Gas Recirculation")
SCR = EngineTech(name="scr", description="Selective Catalytic Reduction")
LNT_DPF = EngineTech(
    name="lnt+dpf", description="Lean NOx Trap and Diesel Particulate Filter"
)

# endregion
################################################################################################
# region Pollutants
################################################################################################
UNKNOWN_POLLUTANT = Pollutant(name="unknown")
HG = Pollutant(name="Hg", description="Mercury")
CD = Pollutant(name="Cd", description="Cadmium")
ZN = Pollutant(name="Zn", description="Zinc")
CU = Pollutant(name="Cu", description="Copper")
CO = Pollutant(name="CO", description="Carbon oxide")
CR = Pollutant(name="Cr", description="Chromium")
AS = Pollutant(name="As", description="Arsenic")
BC = Pollutant(name="BC", description="Black Carbon")
NI = Pollutant(name="Ni", description="Nickel")
SE = Pollutant(name="Se", description="Selenium")
PB = Pollutant(name="Pb", description="Lead")
NH3 = Pollutant(name="NH3", description="Ammonia")
CH4 = Pollutant(name="CH4", description="Methane")
N2O = Pollutant(name="N2O", description="Nitrous oxide")
CO2 = Pollutant(name="CO2", description="Carbon dioxide")
HC = Pollutant(name="HC", description="Hydrocarbon")
H2O = Pollutant(name="H2O", description="Water")
SO2 = Pollutant(name="SO2", description="Sulfur dioxide")
EC = Pollutant(name="EC", description="Elemental carbon")
ENERGY_CONSUMPTION = Pollutant(
    name="energy consumption", description="Energy consumption"
)
PCDD_F = Pollutant(
    name="PCDD/F", description="Polychlorinated dibenzo-p-dioxins and dibenzofurans"
)
SOX = Pollutant(name="SOx", description="Sulfur oxides")
NOX = Pollutant(name="NOx", description="Nitric oxide and nitrogen dioxide")
NMVOC = Pollutant(name="NMVOC", description="Non-methane volatile organic compound")
VOC = Pollutant(name="VOC", description="Volatile organic compound")
PM2_5 = Pollutant(
    name="PM10",
    description="Particulate matter fine inhalable, with diameters that are generally 2.5 micrometers and smaller",
)
BENZO_K_FLUORANTHENE = Pollutant(
    name="Benzo(k)fluoranthene", description="Polycyclic aromatic hydrocarbon - C20H12"
)
BENZO_A_PYRENE = Pollutant(
    name="Benzo(a)pyrene", description="Polycyclic aromatic hydrocarbon - C20H12"
)
INDENO_123CD_PYRENE = Pollutant(
    name="Indeno(1,2,3-cd)pyrene",
    description="Polycyclic aromatic hydrocarbon alias o-Phenylenepyrene - C22H12",
)
PM10 = Pollutant(
    name="PM10",
    description="Particulate matter inhalable, with diameters that are generally 10 micrometers and smaller",
)
SFOC = Pollutant(name="SFOC", description="Specific Fuel Oil Consumption")
NO = Pollutant(name="NO", description="Nitric oxide")
SPN23 = Pollutant(name="SPN23", description="Solid Particle Number >23 nm")
PM = Pollutant(name="PM", description="Particulate matter")
# endregion
################################################################################################
# region Units
################################################################################################
G_PER_KM = Unit(name="g/km")
MJ_PER_KM = Unit(name="MJ/km")
PARTS_PER_KM = Unit(name="#/km")
PARTS_PER_KWH = Unit(name="#/kWh")
G_PER_KWH = Unit(name="g/kWh")
# endregion
################################################################################################
# region Units
################################################################################################
UNKNOWN_MODE = TrafficMode(name="unknown")
RURAL = TrafficMode(name="rural")
HIGHWAY = TrafficMode(name="highway")
URBAN_PEAK = TrafficMode(name="urban peak")
URBAN_OFF_PEAK = TrafficMode(name="urban off peak")
HOT = TrafficMode(name="hot")
COLD = TrafficMode(name="cold")
# endregion
################################################################################################
# region Maps
################################################################################################
CAT_SIZE_MAP = {
    "mini": CategorySizes.MINI,
    "small": CategorySizes.SMALL,
    "medium": CategorySizes.MEDIUM,
    "large-suv-executive": CategorySizes.LARGE_SUV_EXECUTIVE,
    "2-stroke": CategorySizes.TWO_STROKE,
    "n1-i": CategorySizes.N1_I,
    "n1-ii": CategorySizes.N1_II,
    "n1-iii": CategorySizes.N1_III,
    ">3,5 t": CategorySizes.GT_3_5,
    "rigid <=7,5 t": CategorySizes.HDV_RIGID_LTE_7_5,
    "rigid 7,5 - 12 t": CategorySizes.HDV_RIGID_BETWEEN_7_5_AND_12,
    "rigid 12 - 14 t": CategorySizes.HDV_RIGID_BETWEEN_12_AND_14,
    "rigid 14 - 20 t": CategorySizes.HDV_RIGID_BETWEEN_14_AND_20,
    "rigid 20 - 26 t": CategorySizes.HDV_RIGID_BETWEEN_20_AND_26,
    "rigid 26 - 28 t": CategorySizes.HDV_RIGID_BETWEEN_26_AND_28,
    "rigid 28 - 32 t": CategorySizes.HDV_RIGID_BETWEEN_28_AND_32,
    "rigid >32 t": CategorySizes.HDV_RIGID_GT_32,
    "articulated 14 - 20 t": CategorySizes.HDV_ARTICULATED_BETWEEN_14_AND_20,
    "articulated 20 - 28 t": CategorySizes.HDV_ARTICULATED_BETWEEN_20_AND_28,
    "articulated 28 - 34 t": CategorySizes.HDV_ARTICULATED_BETWEEN_28_AND_34,
    "articulated 34 - 40 t": CategorySizes.HDV_ARTICULATED_BETWEEN_34_AND_40,
    "articulated 40 - 50 t": CategorySizes.HDV_ARTICULATED_BETWEEN_40_AND_50,
    "articulated 50 - 60 t": CategorySizes.HDV_ARTICULATED_BETWEEN_50_AND_60,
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
    "atv": CategorySizes.ATV,
    "micro-car": CategorySizes.MICRO_CAR,
    "mini-cars": CategorySizes.MICRO_CAR,
    "mini cars": CategorySizes.MICRO_CAR,
}


FUEL_MAP = {
    "petrol": PETROL,
    "petrol phev ~ petrol": PETROL,
    "lpg bifuel ~ petrol": PETROL,
    "cng bifuel ~ petrol": PETROL,
    "diesel": DIESEL,
    "diesel hybrid ~ diesel": DIESEL,
    "diesel phev ~ diesel": DIESEL,
    "petrol hybrid": HYBRID_PETROL,
    "diesel hybrid ~ electricity": ELECTRICITY,
    "petrol phev ~ electricity": ELECTRICITY,
    "diesel phev ~ electricity": ELECTRICITY,
    "biodiesel": BIODIESEL,
    "bioethanol": BIOETHANOL,
    "lpg bifuel ~ lpg": LPG,
    "lpg": LPG,
    "cng bifuel ~ cng": CNG,
    "cng": CNG,
}

FUEL_COMPAT_MAP = {
    "petrol": PETROL,
    "petrol phev": PHEV_PETROL,
    "petrol phev ~ petrol": PHEV_PETROL,
    "petrol phev ~ electricity": PHEV_PETROL,
    "petrol hybrid": HYBRID_PETROL,
    "diesel": DIESEL,
    "diesel phev ~ diesel": PHEV_DIESEL,
    "diesel phev ~ electricity": PHEV_DIESEL,
    "diesel phev": PHEV_DIESEL,
    "diesel hybrid": HYBRID_DIESEL,
    "diesel hybrid ~ diesel": HYBRID_DIESEL,
    "diesel hybrid ~ electricity": HYBRID_DIESEL,
    "biodiesel": BIODIESEL,
    "lpg bifuel": LPG_BIFUEL,
    "lpg bifuel ~ lpg": LPG_BIFUEL,
    "lpg bifuel ~ petrol": LPG_BIFUEL,
    "lpg": LPG,
    "cng bifuel": CNG_BIFUEL,
    "cng bifuel ~ cng": CNG_BIFUEL,
    "cng bifuel ~ petrol": CNG_BIFUEL,
    "cng": CNG,
    "e85": E85,
    "electricity": ELECTRICITY,
}
# endregion
################################################################################################
