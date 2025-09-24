from __future__ import annotations

from typing import TYPE_CHECKING

from .emission_transformer import EmissionTransformer

if TYPE_CHECKING:
    from typing import List


class CopertEmissionTransformer(EmissionTransformer):
    def __init__(self) -> None:
        emissions: List[str] = [
            "CO",
            "NMVOC",
            "NOx",
            "N2O",
            "NH3",
            "Pb",
            "CO2_lube",
            "CO2",
            "PM2_5",
            "o_phenylenepyrene",
            "benzo_k_fluoranthene",
            "benzo_b_fluoranthene",
            "benzo_a_pyrene",
        ]

        emission_name_map = {
            "CO2_lube": "CO2"
        }
        super().__init__(emissions, emission_name_map)
