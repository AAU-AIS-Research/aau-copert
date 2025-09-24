from abc import ABC
from pathlib import Path
from typing import IO, Any, Dict, List, overload

import pandas
from greenroad.core import constants, utils
from greenroad.core.model import CategorySizes
from pandas import DataFrame


class BaseProfileReader(ABC):
    def __init__(self, sheet_names: List[str]) -> None:
        self.__sheet_names = sheet_names

    @overload
    def read(self, file: Path) -> Dict[str, DataFrame]:
        pass

    @overload
    def read(self, file: IO[Any]) -> Dict[str, DataFrame]:
        pass

    @overload
    def read(self, file: bytes) -> Dict[str, DataFrame]:
        pass

    @overload
    def read(self, file: str) -> Dict[str, DataFrame]:
        pass

    def read(self, file) -> Dict[str, DataFrame]:
        sheets: Dict[str, DataFrame] = pandas.read_excel(file, sheet_name=self.__sheet_names)  # type: ignore

        for sheet, df in sheets.items():
            utils.lower_df_columns(df)
            utils.lower_df_strdata(df)
            df = df.drop(labels="checksum", axis="columns", errors="ignore").dropna(
                axis="columns", how="all"
            )

            if "segment" in df.columns:
                df["segment"] = df["segment"].apply(lambda x: CategorySizes(x).value)
            if "fuel" in df.columns and sheet != "fuel":
                values = df["fuel"].map(constants.FUEL_COMPAT_MAP)
                df["fuel"] = values.apply(lambda x: x.name)
                df["fuel_dsc"] = values.apply(lambda x: x.description)

            sheets[sheet] = df

        return sheets


class Tier1ProfileReader(BaseProfileReader):
    def __init__(self) -> None:
        super().__init__(["congestion", "model"])


class Tier2ProfileReader(Tier1ProfileReader):
    pass


class Tier3ProfileReader(BaseProfileReader):
    def __init__(self) -> None:
        super().__init__(
            ["congestion", "model", "engine_tech", "temperature", "fuel", "bifuel percentage"]
        )
