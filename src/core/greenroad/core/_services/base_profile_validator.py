from abc import ABC, abstractmethod
from typing import Dict, List

from greenroad.core.errors import ProfileValidationError
from pandas import DataFrame
from ..typing import CongestionValidator


class BaseProfileValidator(ABC):
    def __init__(
            self,
            vehicle_categories: List[str],
            model_columns: List[str],
            congestion_validator: CongestionValidator
    ) -> None:
        self._vehicle_categories = vehicle_categories
        self._model_cols = model_columns
        self._congestion_validator = congestion_validator
        super().__init__()

    def validate_model(self, df: DataFrame) -> None:
        for column in self._model_cols:
            if column not in df.columns:
                raise ProfileValidationError(f"{column} missing in model sheet")

        dist = df["distribution"]

        if dist[(dist > 0) & (dist < 1)].isnull().values.any():  # type: ignore
            raise ProfileValidationError("Model Table: At least one value is out of range [0; 1]")

        zero_or_one = df.groupby("category")["distribution"].sum().apply(lambda x: x == 0 or abs(x - 1) < 0.000001)
        if not zero_or_one.eq(True).all():
            raise ProfileValidationError("Model Table: Not all category groups sum to 0 or 1")

    @abstractmethod
    def validate(self, sheets: Dict[str, DataFrame]) -> None:
        # TODO: congestion sheet is currently only implemented for Tier 3 but should also be implemented for tier 1 and 2
        self._congestion_validator.validate((sheets["congestion"]))
        self.validate_model(sheets["model"])
