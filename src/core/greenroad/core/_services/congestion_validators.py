from __future__ import annotations

from typing import TYPE_CHECKING

from greenroad.core.errors import ProfileValidationError
from greenroad.core.model import RoadClasses
from greenroad.core.typing import CongestionValidator

if TYPE_CHECKING:
    from pandas import DataFrame, Series
    from typing import Callable


class Tier1CongestionValidator(CongestionValidator):
    def __init__(self):
        self.__valid_segment_types: set[str] = {r.value for r in RoadClasses}
        self._checks: list[Callable[[Series], None]] = [
            self._validate_segment_type,
            self._validate_aadt,
            self._validate_share,
        ]
        self._vehicle_categories = [
            "passenger car",
            "light commercial vehicle",
            "heavy-duty vehicle",
            "l-category"
        ]

    def validate(self, df: DataFrame) -> None:
        # iterrows is slow but the row count is low
        # therefore it is feasible here
        for i, row in df.iterrows():
            for check in self._checks:
                check(row)

    def _validate_segment_type(self, row: Series):
        segment_type = row["segment type"]
        if segment_type not in self.__valid_segment_types:
            raise ProfileValidationError(
                f"Congestion sheet: {segment_type} is not a valid segment type. "
                f"Choose one of {self.__valid_segment_types}"
            )

    def _validate_aadt(self, row: Series):
        if row["aadt"] is None:
            raise ProfileValidationError("aadt cannot be None")

    def _validate_share(self, row: Series):
        row = row[self._vehicle_categories]
        self._ensure_not_none(row)
        if not row.between(0, 1).all():
            raise ProfileValidationError(f"Congestion sheet: Share must be between 0 and 1.")
        if abs(row.sum() - 1) > 0.00001:
            raise ProfileValidationError(f"Congestion sheet: Shares must sum to 1.")

    @staticmethod
    def _ensure_not_none(row: Series) -> None:
        if row.isnull().any():
            raise ProfileValidationError(f"Congestion sheet: {[name for name in row.index]} cannot be none.")


class Tier2CongestionValidator(Tier1CongestionValidator):
    def __init__(self):
        super().__init__()
        self._vehicle_categories.append("bus")


class Tier3CongestionValidator(Tier2CongestionValidator):
    def __init__(self):
        super().__init__()
        self._checks.append(self._validate_speed)

    def __validate_segment_type(self, row: Series):
        segment_type = row["segment type"]
        if segment_type not in self.__valid_segment_types:
            raise ProfileValidationError(
                f"Congestion sheet: {segment_type} is not a valid segment type. "
                f"Choose one of {self.__valid_segment_types}"
            )

    def _validate_aadt(self, row: Series):
        self._ensure_not_none(row[["morning peak aadt", "afternoon peak aadt", "off peak aadt"]])

    def _validate_speed(self, row: Series):
        self._ensure_not_none(row[["morning peak speed", "afternoon peak speed", "off peak speed"]])
