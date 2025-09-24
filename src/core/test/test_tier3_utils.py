from csv import DictReader
from pathlib import Path

import pytest
from greenroad.core import tier3_utils
from greenroad.core.model import (
    Categories,
    CategorySizes,
    ColdEmissionParameter,
    EuroStandards,
    HotEmissionParameter,
    Pollutants,
)


class ColdOverEmissionTestEntry(ColdEmissionParameter):
    speed: float
    temperature: float
    expected: float


def get_hot_param_test_data():
    with open(Path(__file__).parent / "./data/hot_param_test_data.csv") as f:
        yield from DictReader(f, delimiter=";")


def get_cold_over_emission_test_data():
    with open(Path(__file__).parent / "./data/cold_over_emission_test_data.csv") as f:
        for row in DictReader(f, delimiter=";"):
            row["size"] = CategorySizes.UNKNOWN
            row["compatible_fuel"] = ""
            yield ColdOverEmissionTestEntry.parse_obj(row)


def test_calculate_hot_emission_factor() -> None:
    for row in get_hot_param_test_data():
        params = HotEmissionParameter(
            category=Categories.UNKNOWN,
            fuel="",
            compatible_fuel="",
            size=CategorySizes.UNKNOWN,
            euro_norm=EuroStandards.UNKNOWN,
            engine_tech="",
            pollutant=Pollutants.UNKNOWN,
            traffic_mode="",
            min_speed=int(row["min_speed"]),
            max_speed=int(row["max_speed"]),
            load=1,
            road_slope=0,
            alpha=float(row["alpha"]),
            beta=float(row["beta"]),
            gamma=float(row["gamma"]),
            delta=float(row["delta"]),
            epsilon=float(row["epsilon"]),
            zeta=float(row["zeta"]),
            eta=float(row["eta"]),
            reduction_factor=float(row["reduction_factor"]),
        )
        actual = tier3_utils.calculate_hot_emission_factor(float(row["speed"]), params)
        expected = float(row["expected"])
        assert actual == pytest.approx(expected, abs=1e-2)


@pytest.mark.parametrize(
    "trip_length,temperature,expected",
    [
        (12, 0, 0.3420),
        (12, 5, 0.3164),
        (12, 10, 0.2908),
        (12, 15, 0.2652),
        (12, 20, 0.2396),
        (24, 0, 0.0366),
        (24, 5, 0.0341),
        (24, 10, 0.0316),
        (24, 15, 0.0291),
        (24, 20, 0.0266),
    ],
)
def test_calculate_cold_milage_percent(
    trip_length: float, temperature: float, expected: float
) -> None:
    actual = tier3_utils.calculate_cold_milage_percent(trip_length, temperature)
    assert actual == pytest.approx(expected)


def test_calculate_cold_over_emission():
    for row in get_cold_over_emission_test_data():
        params = ColdEmissionParameter.parse_obj(row)
        actual = tier3_utils.calculate_cold_over_emission(
            row.speed, row.temperature, params
        )
        assert actual == pytest.approx(row.expected)
