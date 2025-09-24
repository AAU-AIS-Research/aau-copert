from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Any, Dict, Mapping, Optional, Sequence


class EmissionTransformer:
    def __init__(
        self,
        emissions: Sequence[str],
        emission_name_map: Optional[Mapping[str, str]] = None,
    ) -> None:
        self.__emissions: Sequence[str] = emissions
        self.__emission_name_map: Mapping[str, str] = emission_name_map or {}
        # CO2, CH4 and N2O are based on mail from Brian Rambøll 11/11/2022
        self.__gwp100: Dict[str, int] = {
            "CO2": 1,
            "CH4": 28,
            "N2O": 265,
            "CHF3": 14800,
            "CH2F2": 675,
            "CH3F": 92,
            "CF3CHFCHFCF2CF3": 1640,
        }

    @property
    def emissions(self) -> Sequence[str]:
        return self.__emissions

    @property
    def emission_name_map(self) -> Mapping[str, str]:
        return self.__emission_name_map

    @property
    def gwp100(self) -> Mapping[str, int]:
        return self.__gwp100

    def __call__(self, row: Dict[str, Any]) -> None:
        row["CO2e"] = 0

        for emission in self.emissions:
            if row[emission] is None:
                continue
            self.__upscale_emission(emission, row)
            self.__co2e(emission, row)

    def __upscale_emission(self, emission: str, row: Dict[str, Any]) -> None:
        row[emission] *= row["aadt"] * row["length"]

    def __co2e(self, emission: str, row: Dict[str, Any]) -> None:
        emission_name: str = self.emission_name_map.get(emission, emission)
        co2e_factor = self.gwp100.get(emission_name)
        if co2e_factor is None:
            return

        row["CO2e"] += row[emission] * co2e_factor
