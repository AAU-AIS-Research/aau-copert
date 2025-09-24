from __future__ import annotations
import pytest
from pandas import DataFrame
from greenroad.core.services import Tier3CongestionValidator
from greenroad.core.errors import ProfileValidationError
from greenroad.core.model import RoadClasses, OSMRoadClasses


@pytest.fixture()
def validator():
    return Tier3CongestionValidator()


@pytest.mark.parametrize(
    "segment_type",
    [r.value for r in RoadClasses]
)
def test_valid_congestion_segment_type(segment_type: str, validator: Tier3CongestionValidator):
    df = DataFrame([{
        "segment type": segment_type,
        "morning peak aadt": 0,
        "afternoon peak aadt": 0,
        "off peak aadt": 0,
        "morning peak speed": 0,
        "afternoon peak speed": 0,
        "off peak speed": 0,
        "passenger car": 0.2,
        "light commercial vehicle": 0.2,
        "heavy-duty vehicle": 0.2,
        "bus": 0.2,
        "l-category": 0.2
    }])
    validator.validate(df)


@pytest.mark.parametrize(
    "segment_type",
    [
        "foo",
        "bar",
        OSMRoadClasses.CYCLEWAY.value,
        OSMRoadClasses.FERRY.value,
        OSMRoadClasses.FOOTWAY.value,
        OSMRoadClasses.LIVING_STREET.value,
        OSMRoadClasses.PATH.value,
        OSMRoadClasses.PEDESTRIAN.value,
        OSMRoadClasses.RAIL.value,
        OSMRoadClasses.STEPS.value,
        OSMRoadClasses.TRACK.value,
    ]
)
def test_invalid_congestion_segment_type(segment_type: str, validator: Tier3CongestionValidator):
    df = DataFrame([{
        "segment type": segment_type,
        "morning peak aadt": 0,
        "afternoon peak aadt": 0,
        "off peak aadt": 0,
        "morning peak speed": 0,
        "afternoon peak speed": 0,
        "off peak speed": 0,
        "passenger car": 0.2,
        "light commercial vehicle": 0.2,
        "heavy-duty vehicle": 0.2,
        "bus": 0.2,
        "l-category": 0.2
    }])
    with pytest.raises(ProfileValidationError):
        validator.validate(df)


@pytest.mark.parametrize(
    "morning_peak,afternoon_peak,off_peak",
    [
        (0, 0, 0),
        (1, 10, 100),
        (100, 10, 1),
        (1, 0, 0),
        (0, 1, 0),
        (0, 0, 1)
    ]
)
def test_valid_congestion_aadt(
        morning_peak: int,
        afternoon_peak: int,
        off_peak: int,
        validator: Tier3CongestionValidator
):
    df = DataFrame([{
        "segment type": RoadClasses.PRIMARY.value,
        "morning peak aadt": morning_peak,
        "afternoon peak aadt": afternoon_peak,
        "off peak aadt": off_peak,
        "morning peak speed": 0,
        "afternoon peak speed": 0,
        "off peak speed": 0,
        "passenger car": 0.2,
        "light commercial vehicle": 0.2,
        "heavy-duty vehicle": 0.2,
        "bus": 0.2,
        "l-category": 0.2
    }])
    validator.validate(df)


@pytest.mark.parametrize(
    "morning_peak,afternoon_peak,off_peak",
    [
        (None, None, None),
        (0, None, 0),
        (None, None, 0),
        (None, 0, 0),
        (0, None, 0),
        (0, 0, None)
    ]
)
def test_invalid_congestion_aadt(
        morning_peak: int | None,
        afternoon_peak: int | None,
        off_peak: int | None,
        validator: Tier3CongestionValidator
):
    df = DataFrame([{
        "segment type": RoadClasses.PRIMARY.value,
        "morning peak aadt": morning_peak,
        "afternoon peak aadt": afternoon_peak,
        "off peak aadt": off_peak,
        "morning peak speed": 0,
        "afternoon peak speed": 0,
        "off peak speed": 0,
        "passenger car": 0.2,
        "light commercial vehicle": 0.2,
        "heavy-duty vehicle": 0.2,
        "bus": 0.2,
        "l-category": 0.2
    }])
    with pytest.raises(ProfileValidationError):
        validator.validate(df)


@pytest.mark.parametrize(
    "morning_peak,afternoon_peak,off_peak",
    [
        (0, 0, 0),
        (1, 10, 100),
        (100, 10, 1),
        (1, 0, 0),
        (0, 1, 0),
        (0, 0, 1)
    ]
)
def test_valid_congestion_speed(
        morning_peak: int,
        afternoon_peak: int,
        off_peak: int,
        validator: Tier3CongestionValidator
):
    df = DataFrame([{
        "segment type": RoadClasses.PRIMARY.value,
        "morning peak aadt": 0,
        "afternoon peak aadt": 0,
        "off peak aadt": 0,
        "morning peak speed": morning_peak,
        "afternoon peak speed": afternoon_peak,
        "off peak speed": off_peak,
        "passenger car": 0.2,
        "light commercial vehicle": 0.2,
        "heavy-duty vehicle": 0.2,
        "bus": 0.2,
        "l-category": 0.2
    }])
    validator.validate(df)


@pytest.mark.parametrize(
    "morning_peak,afternoon_peak,off_peak",
    [
        (None, None, None),
        (0, None, 0),
        (None, None, 0),
        (None, 0, 0),
        (0, None, 0),
        (0, 0, None)
    ]
)
def test_invalid_congestion_speed(
        morning_peak: int | None,
        afternoon_peak: int | None,
        off_peak: int | None,
        validator: Tier3CongestionValidator
):
    df = DataFrame([{
        "segment type": RoadClasses.PRIMARY.value,
        "morning peak aadt": 0,
        "afternoon peak aadt": 0,
        "off peak aadt": 0,
        "morning peak speed": morning_peak,
        "afternoon peak speed": afternoon_peak,
        "off peak speed": off_peak,
        "passenger car": 0.2,
        "light commercial vehicle": 0.2,
        "heavy-duty vehicle": 0.2,
        "bus": 0.2,
        "l-category": 0.2
    }])
    with pytest.raises(ProfileValidationError):
        validator.validate(df)


@pytest.mark.parametrize(
    "pc,lcv,hdv,bus,lcat",
    [
        (0.1, 0.1, 0.1, 0.1, 0.6),
        (0.2, 0.2, 0.2, 0.2, 0.2)
    ]
)
def test_valid_congestion_share(
        pc: float,
        lcv: float,
        hdv: float,
        bus: float,
        lcat: float,
        validator: Tier3CongestionValidator
):
    df = DataFrame([{
        "segment type": RoadClasses.PRIMARY.value,
        "morning peak aadt": 0,
        "afternoon peak aadt": 0,
        "off peak aadt": 0,
        "morning peak speed": 0,
        "afternoon peak speed": 0,
        "off peak speed": 0,
        "passenger car": pc,
        "light commercial vehicle": lcv,
        "heavy-duty vehicle": hdv,
        "bus": bus,
        "l-category": lcat
    }])
    validator.validate(df)


@pytest.mark.parametrize(
    "pc,lcv,hdv,bus,lcat",
    [
        (None, None, None, None, None),
        (None, 1, 0, 0, 0),
        (1, None, 0, 0, 0),
        (1, 0, None, 0, 0),
        (1, 0, 0, None, 0),
        (1, 0, 0, 0, None),
        (1.1, 0, 0, 0, 0),
        (0.3, 0.3, 0.3, 0.3, 0.3),
        (0.1, 0.1, 0.1, 0.1, 0.1),
        (0, 0, 0, 0, 0)
    ]
)
def test_invalid_congestion_share(
        pc: float | None,
        lcv: float | None,
        hdv: float | None,
        bus: float | None,
        lcat: float | None,
        validator: Tier3CongestionValidator
):
    df = DataFrame([{
        "segment type": RoadClasses.PRIMARY.value,
        "morning peak aadt": 0,
        "afternoon peak aadt": 0,
        "off peak aadt": 0,
        "morning peak speed": 0,
        "afternoon peak speed": 0,
        "off peak speed": 0,
        "passenger car": pc,
        "light commercial vehicle": lcv,
        "heavy-duty vehicle": hdv,
        "bus": bus,
        "l-category": lcat
    }])
    with pytest.raises(ProfileValidationError):
        validator.validate(df)
