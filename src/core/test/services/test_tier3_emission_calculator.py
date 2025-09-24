from __future__ import annotations

import itertools
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from greenroad.core import data
from greenroad.core.datasources import (
    CSVCH4ColdParamSource,
    CSVColdParamSource,
    CsvHotEmissionParamSource,
    MilageCorrectionCSVSource,
)
from greenroad.core.dto import MonthlyTemperature
from greenroad.core.model import (
    Categories,
    CategorySizes,
    Congestion,
    EmissionRoad,
    EuroStandards,
    FuelEnergyContent,
    RoadClasses,
    RoadContexts,
    Tier3Profile,
    VehicleType,
    FuelTypes,
    FuelBlend
)
from greenroad.core.services import (
    ColdEmissionParamDb,
    ColdMilageCorrectionDb,
    HotEmissionParamDb,
    Tier3RoadEmissionCalculator,
)

if TYPE_CHECKING:
    from typing import Iterator


class RoadNetworkTestSource:
    def __init__(self, aadt: int) -> None:
        self.__aadt = aadt

    def __iter__(self) -> Iterator[EmissionRoad]:
        yield EmissionRoad(
            id=0,
            clazz=RoadClasses.PRIMARY,
            context=RoadContexts.URBAN,
            length=1,
            off_peak_aadt=round(self.__aadt / 3),
            morning_peak_aadt=round(self.__aadt / 3),
            afternoon_peak_aadt=round(self.__aadt / 3),
            off_peak_speed=80,
            morning_peak_speed=80,
            afternoon_peak_speed=80,
            pc_share=1.0,
            lcv_share=0,
            hdv_share=0,
            bus_share=0,
            l_cat_share=0,
        )


# region Fixtures
@pytest.fixture
def hot_param_db() -> HotEmissionParamDb:
    path = Path(__file__).parents[1] / "data" / "hot_emission_params.csv"
    hot_param_source = CsvHotEmissionParamSource(path)
    return HotEmissionParamDb(hot_param_source)


@pytest.fixture
def cold_param_db() -> ColdEmissionParamDb:
    with (
        data.COLD_PARAM_CO.open() as co_file,
        data.COLD_PARAM_NOX.open() as nox_file,
        data.COLD_PARAM_VOC.open() as voc_file,
        data.COLD_PARAM_EC.open() as ec_file,
        data.COLD_PARAM_CH4.open() as ch4_file,
    ):
        co = iter(CSVColdParamSource(co_file))
        nox = iter(CSVColdParamSource(nox_file))
        voc = iter(CSVColdParamSource(voc_file))
        ec = iter(CSVColdParamSource(ec_file))
        ch4 = iter(CSVCH4ColdParamSource(ch4_file))
        params = itertools.chain(co, nox, voc, ec, ch4)

        return ColdEmissionParamDb(params)


@pytest.fixture
def mileage_correction_db() -> ColdMilageCorrectionDb:
    with (
        data.MILAGE_CORRECTION_CO.open() as co_file,
        data.MILAGE_CORRECTION_NOX.open() as nox_file,
        data.MILAGE_CORRECTION_VOC.open() as voc_file,
        data.MILAGE_CORRECTION_EC.open() as ec_file,
    ):
        co = iter(MilageCorrectionCSVSource(co_file))
        nox = iter(MilageCorrectionCSVSource(nox_file))
        voc = iter(MilageCorrectionCSVSource(voc_file))
        ec = iter(MilageCorrectionCSVSource(ec_file))
        params = itertools.chain(co, nox, voc, ec)

        return ColdMilageCorrectionDb(params)


# endregion


def _get_pc_ev_profile() -> Tier3Profile:
    vehicle_type = VehicleType(
        category=Categories.PASSENGER_CAR,
        fuel="electricity",
        compatible_fuel="electricity",
        size=CategorySizes.MEDIUM,
        euro_norm=EuroStandards.EURO_6_D,
        engine_tech="unknown",
        share=1.0,
    )
    congestion = Congestion(
        road_class=RoadClasses.PRIMARY,
        morning_peak_aadt=100,
        afternoon_peak_aadt=100,
        off_peak_aadt=100,
        morning_peak_speed=130,
        afternoon_peak_speed=130,
        off_peak_speed=130,
        pc_share=0.2,
        lcv_share=0.2,
        hdv_share=0.2,
        bus_share=0.2,
        l_cat_share=0.2,
    )
    temp = MonthlyTemperature(month=1, max_temp=3, min_temp=-5, avg_temp=(3 - 5) / 2)

    return Tier3Profile(
        id="test.profile",
        description="Test description",
        congestion=[congestion],
        vehicle_types=[vehicle_type],
        fuel_blends=[],
        temperatures=[temp],
    )


def _get_pc_petrol_profile() -> Tier3Profile:
    vehicle_type = VehicleType(
        category=Categories.PASSENGER_CAR,
        fuel="petrol",
        compatible_fuel="petrol",
        size=CategorySizes.MEDIUM,
        euro_norm=EuroStandards.EURO_6_D,
        engine_tech="gdi",
        share=1.0,
    )
    congestion = Congestion(
        road_class=RoadClasses.PRIMARY,
        morning_peak_aadt=100,
        afternoon_peak_aadt=100,
        off_peak_aadt=100,
        morning_peak_speed=130,
        afternoon_peak_speed=130,
        off_peak_speed=130,
        pc_share=0.2,
        lcv_share=0.2,
        hdv_share=0.2,
        bus_share=0.2,
        l_cat_share=0.2,
    )
    temp = MonthlyTemperature(month=1, max_temp=3, min_temp=-5, avg_temp=(3 - 5) / 2)
    blend = FuelBlend(
        name="petrol",
        energy_content=43.774,
        h_to_c=1.86,
        o_to_c=0,
        density=750,
        s=0,
        pb=0.0016,
        cd=0.0002,
        cu=0.0045,
        cr=0.0063,
        ni=0.0023,
        se=0.0002,
        zn=0.033,
        hg=0.0087,
        arsenic=0.0003,
    )

    return Tier3Profile(
        id="test.profile",
        description="Test description",
        congestion=[congestion],
        vehicle_types=[vehicle_type],
        fuel_blends=[blend],
        temperatures=[temp],
    )


@pytest.mark.parametrize(
    "profile,expected_aadt,expected_co2",
    [(_get_pc_ev_profile(), 90, 0), (_get_pc_petrol_profile(), 90, 15070.99562257835)],
)
def test_calculate(
        profile: Tier3Profile,
        expected_aadt: int,
        expected_co2: float,
        hot_param_db: HotEmissionParamDb,
        cold_param_db: ColdEmissionParamDb,
        mileage_correction_db: ColdMilageCorrectionDb,
) -> None:
    calculator = Tier3RoadEmissionCalculator(
        road_network=RoadNetworkTestSource(expected_aadt),
        profile=profile,
        hot_emission_param_db=hot_param_db,
        cold_emission_param_db=cold_param_db,
        cold_milage_correction_db=mileage_correction_db,
        fuel_energy_content=FuelEnergyContent(),
    )

    co2 = 0
    for row in calculator.calculate():
        co2 += row["CO2"]
        assert row["aadt"] == pytest.approx(expected_aadt / 3)

    assert co2 == pytest.approx(expected_co2)


@pytest.mark.parametrize(
    "profile_morning_peak_aadt,profile_afternoon_peak_aadt,profile_off_peak_aadt,road_morning_peak_aadt,road_afternoon_peak_aadt,road_off_peak_aadt",
    [
        (10, 10, 10, 1, 0, 0),
        (10, 10, 10, 0, 1, 0),
        (10, 10, 10, 0, 0, 1),
        (10, 10, 10, 0, 0, 0),
        (10, 10, 10, 1, 1, 1),
        (10, 10, 10, None, None, None)
    ]
)
def test_aadt_precedence(
        profile_morning_peak_aadt: int,
        profile_afternoon_peak_aadt: int,
        profile_off_peak_aadt: int,
        road_morning_peak_aadt: int | None,
        road_afternoon_peak_aadt: int | None,
        road_off_peak_aadt: int | None,
        hot_param_db: HotEmissionParamDb,
        cold_param_db: ColdEmissionParamDb,
        mileage_correction_db: ColdMilageCorrectionDb
) -> None:
    vehicle_type = VehicleType(
        category=Categories.PASSENGER_CAR,
        fuel=FuelTypes.PETROL.value.name,
        compatible_fuel=FuelTypes.PETROL.value.name,
        size=CategorySizes.MEDIUM,
        euro_norm=EuroStandards.EURO_6_D,
        engine_tech="gdi",
        share=1.0,
    )
    temp = MonthlyTemperature(month=1, max_temp=3, min_temp=-5, avg_temp=(3 - 5) / 2)

    congestion = Congestion(
        road_class=RoadClasses.MOTORWAY,
        morning_peak_aadt=profile_morning_peak_aadt,
        afternoon_peak_aadt=profile_afternoon_peak_aadt,
        off_peak_aadt=profile_off_peak_aadt,
        morning_peak_speed=130,
        afternoon_peak_speed=130,
        off_peak_speed=130,
        pc_share=1,
        lcv_share=0,
        hdv_share=0,
        bus_share=0,
        l_cat_share=0,
    )

    fuel_blend = FuelBlend(
        name=FuelTypes.PETROL.value.name,
        energy_content=43.774,
        h_to_c=1.86,
        o_to_c=0,
        density=750,
        s=0,
        pb=0.0016,
        cd=0.0002,
        cu=0.0045,
        cr=0.0063,
        ni=0.0023,
        se=0.0002,
        zn=0.033,
        hg=0.0087,
        arsenic=0.0003
    )

    profile = Tier3Profile(
        id="test.profile",
        description="Test description",
        congestion=[congestion],
        vehicle_types=[vehicle_type],
        fuel_blends=[fuel_blend],
        temperatures=[temp],
    )

    road = EmissionRoad(
        id=0,
        clazz=RoadClasses.MOTORWAY,
        context=RoadContexts.HIGHWAY,
        length=1,
        off_peak_aadt=road_off_peak_aadt,
        morning_peak_aadt=road_morning_peak_aadt,
        afternoon_peak_aadt=road_afternoon_peak_aadt,
        off_peak_speed=130,
        morning_peak_speed=130,
        afternoon_peak_speed=130,
        pc_share=1.0,
        lcv_share=0,
        hdv_share=0,
        bus_share=0,
        l_cat_share=0,
    )

    calculator = Tier3RoadEmissionCalculator(
        road_network=[road],
        profile=profile,
        hot_emission_param_db=hot_param_db,
        cold_emission_param_db=cold_param_db,
        cold_milage_correction_db=mileage_correction_db,
        fuel_energy_content=FuelEnergyContent(),
    )

    cases = {
        "morning peak": (road.morning_peak_aadt, congestion.morning_peak_aadt),
        "afternoon peak": (road.afternoon_peak_aadt, congestion.afternoon_peak_aadt),
        "off peak": (road.off_peak_aadt, congestion.off_peak_aadt)

    }

    for row in calculator.calculate():
        case = cases[row["context"]]

        if None in {road.morning_peak_aadt, road.afternoon_peak_aadt, road.off_peak_aadt}:
            assert row["aadt"] == case[1]
        else:
            assert row["aadt"] == case[0]


@pytest.mark.parametrize(
    "profile_pc_share,profile_lcv_share,profile_hdv_share,profile_bus_share,profile_lcat_share,road_pc_share,road_lcv_share,road_hdv_share,road_bus_share,road_lcat_share,off_peak_aadt,morning_peak_aadt,afternoon_peak_aadt",
    [
        (1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 100, 100),
        (0, 0, 0, 0, 0, 0.2, 0.2, 0.2, 0.2, 0.2, 100, 100, 100),
        (0.6, 0.1, 0.1, 0.1, 0.1, 0.2, 0.2, 0.2, 0.2, 0.2, 100, 100, 100),
        (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 100, 100),
        (1, 0, 0, 0, 0, None, None, None, None, None, 100, 100, 100)
    ]
)
def test_share_precedence(
        profile_pc_share: float,
        profile_lcv_share: float,
        profile_hdv_share: float,
        profile_bus_share: float,
        profile_lcat_share: float,
        road_pc_share: float | None,
        road_lcv_share: float | None,
        road_hdv_share: float | None,
        road_bus_share: float | None,
        road_lcat_share: float | None,
        off_peak_aadt: int,
        morning_peak_aadt: int,
        afternoon_peak_aadt: int,
        hot_param_db: HotEmissionParamDb,
        cold_param_db: ColdEmissionParamDb,
        mileage_correction_db: ColdMilageCorrectionDb
) -> None:
    vehicles = [
        VehicleType(
            category=Categories.PASSENGER_CAR,
            fuel=FuelTypes.PETROL.value.name,
            compatible_fuel=FuelTypes.PETROL.value.name,
            size=CategorySizes.MEDIUM,
            euro_norm=EuroStandards.EURO_6_D,
            engine_tech="gdi",
            share=1.0,
        ),
        VehicleType(
            category=Categories.LIGHT_COMMERCIAL_VEHICLE,
            fuel=FuelTypes.PETROL.value.name,
            compatible_fuel=FuelTypes.PETROL.value.name,
            size=CategorySizes.N1_II,
            euro_norm=EuroStandards.EURO_6_D,
            engine_tech="gdi",
            share=1.0,
        ),
        VehicleType(
            category=Categories.HEAVY_DUTY_VEHICLE,
            fuel=FuelTypes.DIESEL.value.name,
            compatible_fuel=FuelTypes.DIESEL.value.name,
            size=CategorySizes.HDV_RIGID_LTE_7_5,
            euro_norm=EuroStandards.EURO_VI_DE,
            engine_tech="dpf+scr",
            share=1.0,
        ),
        VehicleType(
            category=Categories.BUS,
            fuel=FuelTypes.DIESEL.value.name,
            compatible_fuel=FuelTypes.DIESEL.value.name,
            size=CategorySizes.BUS_URBAN_STANDARD,
            euro_norm=EuroStandards.EURO_VI_DE,
            engine_tech="dpf+scr",
            share=1.0,
        ),
        VehicleType(
            category=Categories.L_CATEGORY,
            fuel=FuelTypes.DIESEL.value.name,
            compatible_fuel=FuelTypes.DIESEL.value.name,
            size=CategorySizes.MICRO_CAR,
            euro_norm=EuroStandards.EURO_5,
            engine_tech="unknown",
            share=1.0,
        )
    ]

    temp = MonthlyTemperature(month=1, max_temp=3, min_temp=-5, avg_temp=(3 - 5) / 2)

    congestion = Congestion(
        road_class=RoadClasses.MOTORWAY,
        morning_peak_aadt=morning_peak_aadt,
        afternoon_peak_aadt=afternoon_peak_aadt,
        off_peak_aadt=off_peak_aadt,
        morning_peak_speed=130,
        afternoon_peak_speed=130,
        off_peak_speed=130,
        pc_share=profile_pc_share,
        lcv_share=profile_lcv_share,
        hdv_share=profile_hdv_share,
        bus_share=profile_bus_share,
        l_cat_share=profile_lcat_share,
    )

    fuel_blends = [
        FuelBlend(
            name=FuelTypes.PETROL.value.name,
            energy_content=43.774,
            h_to_c=1.86,
            o_to_c=0,
            density=750,
            s=0,
            pb=0.0016,
            cd=0.0002,
            cu=0.0045,
            cr=0.0063,
            ni=0.0023,
            se=0.0002,
            zn=0.033,
            hg=0.0087,
            arsenic=0.0003
        ),
        FuelBlend(
            name=FuelTypes.DIESEL.value.name,
            energy_content=42.695,
            h_to_c=1.86,
            o_to_c=0,
            density=840,
            s=0,
            pb=0.0005,
            cd=0.0005,
            cu=0.0057,
            cr=0.0085,
            ni=0.0002,
            se=0.0001,
            zn=0.018,
            hg=0.0053,
            arsenic=0.0001
        ),
    ]

    profile = Tier3Profile(
        id="test.profile",
        description="Test description",
        congestion=[congestion],
        vehicle_types=vehicles,
        fuel_blends=fuel_blends,
        temperatures=[temp],
    )

    road = EmissionRoad(
        id=0,
        clazz=RoadClasses.MOTORWAY,
        context=RoadContexts.HIGHWAY,
        length=1,
        off_peak_aadt=off_peak_aadt,
        morning_peak_aadt=morning_peak_aadt,
        afternoon_peak_aadt=afternoon_peak_aadt,
        off_peak_speed=130,
        morning_peak_speed=130,
        afternoon_peak_speed=130,
        pc_share=road_pc_share,
        lcv_share=road_lcv_share,
        hdv_share=road_hdv_share,
        bus_share=road_bus_share,
        l_cat_share=road_lcat_share,
    )

    calculator = Tier3RoadEmissionCalculator(
        road_network=[road],
        profile=profile,
        hot_emission_param_db=hot_param_db,
        cold_emission_param_db=cold_param_db,
        cold_milage_correction_db=mileage_correction_db,
        fuel_energy_content=FuelEnergyContent(),
    )

    cases = {
        "morning peak": morning_peak_aadt,
        "afternoon peak": afternoon_peak_aadt,
        "off peak": off_peak_aadt
    }

    for row in calculator.calculate():
        share = None

        if row["category_name"] == Categories.PASSENGER_CAR.value:
            share = profile_pc_share if road_pc_share is None else road_pc_share
        if row["category_name"] == Categories.LIGHT_COMMERCIAL_VEHICLE.value:
            share = profile_lcv_share if road_lcv_share is None else road_lcv_share
        if row["category_name"] == Categories.HEAVY_DUTY_VEHICLE.value:
            share = profile_hdv_share if road_hdv_share is None else road_hdv_share
        if row["category_name"] == Categories.BUS.value:
            share = profile_bus_share if road_bus_share is None else road_bus_share
        if row["category_name"] == Categories.L_CATEGORY.value:
            share = profile_bus_share if road_bus_share is None else road_bus_share

        assert row["aadt"] == share * cases[row["context"]]
