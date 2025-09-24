from typing import Dict
from .tier1_profile_validator import Tier1ProfileValidator
from pandas import DataFrame
from greenroad.core.typing import CongestionValidator


class Tier2ProfileValidator(Tier1ProfileValidator):
    def __init__(self, congestion_validator: CongestionValidator) -> None:
        super().__init__(congestion_validator)
        self._vehicle_categories.append("bus")
        self._model_cols.extend(["segment", "euro standard"])

    def validate(self, sheets: Dict[str, DataFrame]) -> None:
        return super().validate(sheets)
