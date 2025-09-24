from __future__ import annotations

from pandas import DataFrame
from pygrametl.datasources import PandasSource

from greenroad.core.etl.dimensions import (
    CategoryDim,
    CatSizeDim,
    FuelDim,
    RoadClassDim,
    TechnologyDim,
    Tier2ProfileMeta,
)
from greenroad.core.etl.facts import Tier2CongestionProfile, Tier2Profile
from greenroad.core.typing import BulkLoader

from ..errors import ProfileLoadError
from .base_profile_validator import BaseProfileValidator
from .tier1_profile_loader import Tier1ProfileLoader


class Tier2ProfileLoader(Tier1ProfileLoader):
    def __init__(
        self,
        profile_validator: BaseProfileValidator,
        bulk_loader: BulkLoader,
    ) -> None:
        super().__init__(profile_validator, bulk_loader)
        self._categories.append("bus")

    def load(
        self, name: str, description: str | None, sheets: dict[str, DataFrame]
    ) -> None:
        self._validator.validate(sheets)

        profile_meta_no = self.__load_profile_meta(name, description)
        self.__load_congestion_profile(profile_meta_no, sheets)
        self.__load_profile(profile_meta_no, sheets)

    def __load_profile_meta(self, name, description) -> int:
        profile_meta = Tier2ProfileMeta(self._bulk_loader)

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
        fact = Tier2CongestionProfile(bulkloader=self._bulk_loader)

        col_map = {
            "class_name": "segment type",
            "pc_share": "passenger car",
            "lcv_share": "light commercial vehicle",
            "hdv_share": "heavy-duty vehicle",
            "bus_share": "bus",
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
        profile_meta = Tier2ProfileMeta(self._bulk_loader)
        category = CategoryDim(self._bulk_loader)
        fuel = FuelDim(self._bulk_loader)
        tech = TechnologyDim(self._bulk_loader)
        size = CatSizeDim(self._bulk_loader)

        profile = Tier2Profile(self._bulk_loader, dependencies=[profile_meta])

        name_map = {
            "category_name": "category",
            "fuel_name": "fuel",
            "tech_name": "euro standard",
            "size_name": "segment",
            "share": "distribution",
        }

        for row in PandasSource(sheets["model"]):
            row["profile_meta_no"] = profile_meta_no
            row["category_no"] = category.lookup(row, name_map)
            row["fuel_no"] = fuel.lookup(row, name_map)
            row["tech_no"] = tech.lookup(row, name_map)
            row["cat_size_no"] = size.lookup(row, name_map)
            profile.insert(row, name_map)
        profile.endload()
