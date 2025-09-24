from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

import pandas
from ..errors import ProfileLoadError
from greenroad.core.etl.dimensions import (
    FuelDim,
    Tier3ProfileMeta,
    RoadClassDim,
    CategoryDim,
    CatSizeDim,
    TechnologyDim,
    EngineTechDim,
)
from greenroad.core.etl.facts import (
    Tier3CongestionProfile,
    Tier3FuelProfile,
    Tier3TemperatureProfile,
    Tier3Profile,
)
from pandas import DataFrame
from pygrametl.datasources import PandasSource

if TYPE_CHECKING:
    from typing import Optional

    from greenroad.core.services import Tier3ProfileValidator

    from ..typing import BulkLoader


class Tier3ProfileLoader:
    def __init__(
        self,
        validator: Tier3ProfileValidator,
        bulk_loader: BulkLoader,
    ) -> None:
        self.__validator = validator
        self.__bulk_loader = bulk_loader

    def load(
        self, name: str, description: Optional[str], sheets: dict[str, DataFrame]
    ) -> None:
        self.__validator.validate(sheets)

        profile_meta_no = self.__load_profile_meta(name, description)
        self.__load_congestion_profile(profile_meta_no, sheets)
        self.__load_temperature_profile(profile_meta_no, sheets)
        self.__load_fuel_profile(profile_meta_no, sheets)
        self.__load_profile(profile_meta_no, sheets)

    def __load_profile_meta(self, name: str, description: Optional[str]) -> int:
        profile_meta = Tier3ProfileMeta(self.__bulk_loader)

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
        road_class_dim = RoadClassDim(bulkloader=self.__bulk_loader)
        fact = Tier3CongestionProfile(bulkloader=self.__bulk_loader)

        col_map = {
            "class_name": "segment type",
            "morning_peak_aadt": "morning peak aadt",
            "afternoon_peak_aadt": "afternoon peak aadt",
            "off_peak_aadt": "off peak aadt",
            "morning_peak_speed": "morning peak speed",
            "afternoon_peak_speed": "afternoon peak speed",
            "off_peak_speed": "off peak speed",
            "pc_share": "passenger car",
            "lcv_share": "light commercial vehicle",
            "hdv_share": "heavy-duty vehicle",
            "bus_share": "bus",
            "l_cat_share": "l-category"
        }

        for row in PandasSource(data):
            row["profile_meta_no"] = profile_meta_no
            row["class_no"] = road_class_dim.lookup(row, namemapping=col_map)
            fact.insert(row, namemapping=col_map)

        fact.endload()

    def __load_temperature_profile(
        self, profile_meta_no: int, sheets: dict[str, DataFrame]
    ) -> None:
        data = sheets["temperature"]
        fact = Tier3TemperatureProfile(self.__bulk_loader)

        for row in PandasSource(data):
            row["profile_meta_no"] = profile_meta_no
            row["month_no"] = datetime.strptime(row["month"], "%B").month
            fact.insert(
                row,
                namemapping={
                    "min_temp": "min °c",
                    "max_temp": "max °c",
                    "avg_temp": "avg °c",
                },
            )
        fact.endload()

    def __load_fuel_profile(
        self, profile_meta_no: int, sheets: dict[str, DataFrame]
    ) -> None:
        data = sheets["fuel"]
        fuel_dim = FuelDim(self.__bulk_loader)
        fact = Tier3FuelProfile(self.__bulk_loader)

        for row in PandasSource(data):
            row["profile_meta_no"] = profile_meta_no
            row["fuel_no"] = fuel_dim.lookup(row, namemapping={"fuel_name": "fuel"})
            fact.insert(
                row,
                namemapping={
                    "energy_content": "energy content (mj/kg)",
                    "h_to_c": "hydrogen to carbon ratio (h:c)",
                    "o_to_c": "oxygen to carbon ratio (o:c)",
                    "density": "density (kg/m3)",
                    "s": "s (mg/kg)",
                    "pb": "pb (mg/kg)",
                    "cd": "cd (mg/kg)",
                    "cu": "cu (mg/kg)",
                    "cr": "cr (mg/kg)",
                    "ni": "ni (mg/kg)",
                    "se": "se (mg/kg)",
                    "zn": "zn (mg/kg)",
                    "hg": "hg (mg/kg)",
                    "arsenic": "as (mg/kg)",
                },
            )
        fact.endload()

    def __load_profile(
        self, profile_meta_no: int, sheets: dict[str, DataFrame]
    ) -> None:
        engine_tech = sheets["engine_tech"]
        engine_tech = self._contract_engine_tech(engine_tech)


        model = sheets["model"]
        model = model.merge(
            engine_tech,
            on=["category", "fuel", "segment", "euro standard"],
            how="outer",
        )
        index = model["tech share"].notna()
        model.loc[index, "distribution"] = (
            model[index]["distribution"] * model[index]["tech share"]
        )
        model = model.drop(["tech share"], axis="columns")


        bifuel_persentage = self._contract_bifuel_percentage(sheets["bifuel percentage"])
        model = model.merge(
            bifuel_persentage,
            on=["category", "fuel", "segment", "euro standard"],
            how="outer",
        )

        model["fuel share"] = model["fuel share"].fillna(1)
        model["distribution"] = model["distribution"] * model["fuel share"]
        model["active fuel"] = model["active fuel"].fillna(model["fuel"])

        compat_fuel_map = {
            "fuel_name": "fuel"
        }
        fuel_map = {
            "fuel_name": "active fuel"
        }
        name_mapping = {
            "category_name": "category",
            "size_name": "segment",
            "tech_name": "euro standard",
            "eng_tech": "tech",
            "share": "distribution",
        }

        category_dim = CategoryDim(self.__bulk_loader)
        fuel_dim = FuelDim(self.__bulk_loader)
        cat_size_dim = CatSizeDim(self.__bulk_loader)
        tech_dim = TechnologyDim(self.__bulk_loader)
        engine_tech_dim = EngineTechDim(self.__bulk_loader)
        fact = Tier3Profile(self.__bulk_loader)

        for row in PandasSource(model):
            if None in (row["euro standard"], row["tech"]):
                print(row)
            row["profile_meta_no"] = profile_meta_no
            row["category_no"] = category_dim.lookup(row, namemapping=name_mapping)
            row["fuel_no"] = fuel_dim.lookup(row, namemapping=fuel_map)
            row["compatible_fuel_no"] = fuel_dim.lookup(row, namemapping=compat_fuel_map)
            row["cat_size_no"] = cat_size_dim.lookup(row, namemapping=name_mapping)
            row["tech_no"] = tech_dim.lookup(row, namemapping=name_mapping)
            row["eng_tech_no"] = (
                engine_tech_dim.lookup(row, namemapping=name_mapping) or 0
            )

            if row["cat_size_no"] is None:
                print(row)

            fact.insert(row, namemapping=name_mapping)

        fact.endload()

    def _contract_engine_tech(self, df: DataFrame) -> DataFrame:
        base_columns = {"category", "fuel", "segment", "euro standard"}

        # First tech
        columns = list(base_columns.union({"first", "first share"}))
        first = df[columns].rename(
            {"first": "tech", "first share": "tech share"}, axis="columns"
        )

        # Second tech
        columns = list(base_columns.union({"second", "second share"}))
        second = df[df["second"].notnull()][columns].rename(
            {"second": "tech", "second share": "tech share"}, axis="columns"
        )

        # Third tech
        columns = list(base_columns.union({"third", "third share"}))
        third = df[df["third"].notnull()][columns].rename(
            {"third": "tech", "third share": "tech share"}, axis="columns"
        )
        return pandas.concat([first, second, third]).reset_index(drop=True)

    def _contract_bifuel_percentage(self, df: DataFrame) -> DataFrame:
        base_columns = {"category", "fuel", "segment", "euro standard"}
        
        columns = list(base_columns.union({"primary fuel", "primary fuel bifuel share"}))
        primary = df[columns].rename(
            {"primary fuel": "active fuel", "primary fuel bifuel share": "fuel share"}, axis="columns"
        )

        columns = list(base_columns.union({"secondary fuel", "secondary fuel bifuel share"}))
        secondary = df[columns].rename(
            {"secondary fuel": "active fuel", "secondary fuel bifuel share": "fuel share"}, axis="columns"
        )

        return pandas.concat([primary, secondary]).reset_index(drop=True)

