from __future__ import annotations

from abc import ABC
from typing import TYPE_CHECKING

import pandas
from pandas import DataFrame

if TYPE_CHECKING:
    from typing import Dict, List


class ProfileModelTransformer(ABC):
    def __init__(self) -> None:
        super().__init__()

    def _transpose(self, df: DataFrame) -> DataFrame:
        return (
            df.set_index("segment type")
            .transpose()
            .rename_axis("category")
            .rename_axis(None, axis="columns")
            .reset_index()
        )

    def transform(self, sheets: Dict[str, DataFrame]) -> DataFrame:
        aadt = sheets["aadt"]
        model = sheets["model"]
        categories = [x for x in aadt.columns if x != "checksum"]
        road_classes = aadt["segment type"]

        vehicle_share = aadt[categories]
        vehicle_share = self._transpose(vehicle_share)
        aadt = aadt[["segment type", "aadt"]]

        dfs: List[DataFrame] = []
        for road_class in road_classes:
            df = vehicle_share[["category", road_class]].rename(
                columns={road_class: "distribution"}
            )
            df["segment type"] = road_class
            dfs.append(df)

        df = pandas.concat(dfs).reset_index(drop=True).merge(model, on="category")
        df["distribution"] = df["distribution_x"] * df["distribution_y"]
        return df.drop(["distribution_x", "distribution_y"], axis="columns").merge(
            aadt, on="segment type"
        )
