from __future__ import annotations

import pandas
from pandas import DataFrame
from pygrametl.datasources import PandasSource

from greenroad.core.etl.dimensions import (
    CategoryDim,
    FuelDim,
    RoadClassDim,
    Tier1ProfileMeta,
)
from greenroad.core.etl.facts import Tier1CongestionProfile, Tier1Profile
from greenroad.core.typing import BulkLoader

from ..errors import ProfileLoadError
from .base_profile_loader import BaseProfileLoader
from .base_profile_validator import BaseProfileValidator


class Tier1ProfileLoader(BaseProfileLoader):
    def __init__(
        self,
        profile_validator: BaseProfileValidator,
        bulk_loader: BulkLoader,
    ) -> None:
        super().__init__(profile_validator)
        self._bulk_loader = bulk_loader
        self._categories = [
            "passenger car",
            "light commercial vehicle",
            "heavy-duty vehicle",
            "l-category",
        ]

    # TODO: Move transformation logic to its own class and inject dependency (decoupling)
    # def _factorize_aadt(self, df: DataFrame) -> DataFrame:
    #     return (
    #         df[self._categories]
    #         .multiply(df["aadt"], axis="index")
    #         .assign(**{"segment type": df["segment type"]})
    #     )

    # def _transpose(self, df: DataFrame) -> DataFrame:
    #     return (
    #         df.set_index("segment type")
    #         .transpose()
    #         .rename_axis("category")
    #         .rename_axis(None, axis="columns")
    #         .reset_index()
    #     )

    # def _transform(self, sheets: dict[str, DataFrame]) -> DataFrame:
    #     aadt = sheets["congestion"]
    #     model = sheets["model"]

    #     vehicle_share = aadt[["segment type"] + self._categories]
    #     vehicle_share = self._transpose(vehicle_share)
    #     aadt = aadt[["segment type", "aadt"]]

    #     dfs: list[DataFrame] = []
    #     for road_class in self._road_classes:
    #         df = vehicle_share[["category", road_class]].rename(
    #             columns={road_class: "distribution"}
    #         )
    #         df["segment type"] = road_class
    #         dfs.append(df)

    #     df = pandas.concat(dfs).reset_index(drop=True).merge(model, on="category")
    #     df["distribution"] = df["distribution_x"] * df["distribution_y"]
    #     return df.drop(["distribution_x", "distribution_y"], axis="columns").merge(
    #         aadt, on="segment type"
    #     )

    def load(
        self, name: str, description: str | None, sheets: dict[str, DataFrame]
    ) -> None:
        self._validator.validate(sheets)

        profile_meta_no = self.__load_profile_meta(name, description)
        self.__load_congestion_profile(profile_meta_no, sheets)
        self.__load_profile(profile_meta_no, sheets)

    def __load_profile_meta(self, name, description) -> int:
        profile_meta = Tier1ProfileMeta(self._bulk_loader)

        record = {"profile_id": name, "dsc": description}
        if profile_meta.lookup(record):
            raise ProfileLoadError(f"A profile named {name} already exists")
        profile_no = profile_meta.insert(record)
        profile_meta.endload()
        return profile_no

    def __load_congestion_profile(
        self, profile_meta_no: int, sheets: dict[str, DataFrame]
    ) -> None:
        data = sheets["congestion"]
        road_class_dim = RoadClassDim(bulkloader=self._bulk_loader)
        fact = Tier1CongestionProfile(bulkloader=self._bulk_loader)

        col_map = {
            "class_name": "segment type",
            "pc_share": "passenger car",
            "lcv_share": "light commercial vehicle",
            "hdv_share": "heavy-duty vehicle",
            "l_cat_share": "l-category",
        }

        for row in PandasSource(data):
            row["profile_meta_no"] = profile_meta_no
            row["class_no"] = road_class_dim.lookup(row, namemapping=col_map)
            fact.insert(row, namemapping=col_map)

        fact.endload()

    def __load_profile(
        self, profile_meta_no: int, sheets: dict[str, DataFrame]
    ) -> None:
        profile_meta = Tier1ProfileMeta(self._bulk_loader)
        category = CategoryDim(self._bulk_loader)
        fuel = FuelDim(self._bulk_loader)
        profile = Tier1Profile(
            bulkloader=self._bulk_loader, dependencies=(profile_meta,)
        )

        name_map = {
            "category_name": "category",
            "fuel_name": "fuel",
            "share": "distribution",
        }
        for row in PandasSource(sheets["model"]):
            row["profile_meta_no"] = profile_meta_no
            row["category_no"] = category.lookup(row, name_map)
            row["fuel_no"] = fuel.lookup(row, name_map)
            profile.insert(row, name_map)
        profile.endload()
