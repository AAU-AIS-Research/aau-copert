from typing import Dict

from .tier2_profile_validator import Tier2ProfileValidator
from pandas import DataFrame
from greenroad.core import constants
from greenroad.core.errors import ProfileValidationError
from greenroad.core.typing import CongestionValidator


class Tier3ProfileValidator(Tier2ProfileValidator):
    def __init__(self, congestion_validator: CongestionValidator) -> None:
        super().__init__(congestion_validator)

    def validate_engine_tech(self, df: DataFrame) -> None:
        cols = ["first share", "second share", "third share"]
        values = df[cols].sum(axis="columns")

        if values.max() != 1 or values.min() != 1:
            raise ProfileValidationError(
                f"The columns {cols} in the engine_tech sheet must all sum up to 1"
            )

    def validate_temperature(self, df: DataFrame) -> None:
        min_temp = -89.2
        if df["min °c"].min() < min_temp or df["max °c"].min() < min_temp:
            raise ProfileValidationError(
                "The lowest temperature ever measured on earth is -89.2 °C, the temperature sheet contains a lower value"
            )

        max_temp = 56.7
        if df["min °c"].max() > max_temp or df["max °c"].max() > max_temp:
            raise ProfileValidationError(
                "The highest temperature ever measured on earth is 56.7 °C, the temperature sheet contains a higher value"
            )

    def validate_fuel(self, df: DataFrame) -> None:
        fuel_validity = df["fuel"].isin(
            {
                constants.PETROL.name,
                constants.DIESEL.name,
                constants.LPG.name,
                constants.CNG.name,
                constants.BIODIESEL.name,
                constants.BIOETHANOL.name,
            }
        )

        if not fuel_validity.all():
            unknowns = df["fuel"].loc[~fuel_validity]
            raise ProfileValidationError(
                f"Unknown fuel {unknowns.values} found in fuel sheet"
            )

        for i in range(1, 15):
            column = df.iloc[:, i]
            if column.lt(0).any():
                raise ProfileValidationError(
                    "No value can be less than 0 in fuel sheet"
                )

    def validate_bifuel_percentage(self, df: DataFrame) -> None:
        total_shares = (
            df["primary fuel bifuel share"] + df["secondary fuel bifuel share"]
        )
        if (total_shares != 1).any():
            raise ProfileValidationError(
                "Primary and secondary fuel/bifuel share must equal 1 (100%)"
            )
        # TODO: Validate fuel names

    def validate(self, sheets: Dict[str, DataFrame]) -> None:
        super().validate(sheets)
        self.validate_engine_tech(sheets["engine_tech"])
        self.validate_temperature(sheets["temperature"])
        self.validate_fuel(sheets["fuel"])
        self.validate_bifuel_percentage(sheets["bifuel percentage"])
