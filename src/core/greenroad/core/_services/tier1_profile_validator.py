from typing import Dict

from pandas import DataFrame

from .base_profile_validator import BaseProfileValidator
from ..typing import CongestionValidator


class Tier1ProfileValidator(BaseProfileValidator):
    def __init__(self, congestion_validator: CongestionValidator) -> None:
        super().__init__(
            [
                "passenger car",
                "light commercial vehicle",
                "heavy-duty vehicle",
                "l-category",
            ],
            ["category", "fuel", "distribution"],
            congestion_validator
        )

    def validate(self, sheets: Dict[str, DataFrame]) -> None:
        return super().validate(sheets)
