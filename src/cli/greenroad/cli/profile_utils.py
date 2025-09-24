from pathlib import Path

import pandas
from greenroad.core import constants, utils
from greenroad.core.model import Tier
from pandas import DataFrame

CATEGORIES = {
    "passenger car",
    "light commercial vehicle",
    "heavy-duty vehicle",
    "l-category",
    "bus",
}


def __get_vehicle_categories(tier: Tier) -> list[str]:
    categories = [
        "passenger car",
        "light commercial vehicle",
        "heavy-duty vehicle",
        "l-category",
    ]
    if tier > Tier.TIER_1:
        categories.append("bus")

    return categories


def validate_aadt(df: DataFrame, tier: Tier) -> None:
    categories = __get_vehicle_categories(tier)
    df = df[categories]
    if df[(df > 0) & (df < 1)].isnull().values.any():
        raise ValueError("AADT Table: At least one value is out of range [0; 1]")

    check_val = df.sum(axis=1).sum()
    if check_val != len(df):
        raise ValueError("AADT Table: Not all rows sum up to 1")


def validate_model(df: DataFrame, tier: Tier) -> None:
    columns = ["category", "fuel", "distribution"]

    if tier > Tier.TIER_1:
        columns.extend(["segment", "euro standard"])

    for column in columns:
        if column not in df.columns:
            raise ValueError(f"{column} missing in model sheet")

    dist = df["distribution"]

    if dist[(dist > 0) & (dist < 1)].isnull().values.any():  # type: ignore any() is available
        raise ValueError("Model Table: At least one value is out of range [0; 1]")

    if len(df.groupby("category")) != dist.sum():
        raise ValueError("Model Table: Not all category groups sum up to 1")


def validate_cold_dist(df: DataFrame) -> None:
    cols = [
        "passenger car",
        "light commercial vehicle",
        "heavy-duty vehicle",
        "bus",
        "l-category",
    ]

    for col in cols:
        if col not in df.columns:
            raise ValueError(f"No column named {col} found in cold_dist sheet profile")

        if df[col].min() < 0 or df[col].max() > 1:
            raise ValueError(f"Values in {col} must be between 0 and 1")


def validate_engine_tech(df: DataFrame) -> None:
    cols = ["first share", "second share", "third share"]
    values = df[cols].sum(axis="columns")

    if values.max() != 1 or values.min() != 1:
        raise ValueError(
            f"The columns {cols} in the engine_tech sheet must all sum up to 1"
        )


def validate_temperature(df: DataFrame) -> None:
    min_temp = -89.2
    if df["min °c"].min() < min_temp or df["max °c"].min() < min_temp:
        raise ValueError(
            "The lowest temperature ever measured on earth is -89.2 °C, the temperature sheet contains a lower value"
        )

    max_temp = 56.7
    if df["min °c"].max() > max_temp or df["max °c"].max() > max_temp:
        raise ValueError(
            "The highest temperature ever measured on earth is 56.7 °C, the temperature sheet contains a higher value"
        )


def validate_fuel(df: DataFrame) -> None:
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
        raise ValueError(f"Unknown fuel {unknowns.values} found in fuel sheet")

    for i in range(1, 15):
        column = df.iloc[:, i]
        if column.lt(0).any():
            raise ValueError("No value can be less than 0 in fuel sheet")


def validate(sheets: dict[str, DataFrame], tier: Tier) -> None:
    try:
        validate_aadt(sheets["aadt"], tier)
        validate_model(sheets["model"], tier)

        if tier == Tier.TIER_3:
            validate_cold_dist(sheets["cold_dist"])
            validate_engine_tech(sheets["engine_tech"])
            validate_temperature(sheets["temperature"])
            validate_fuel(sheets["fuel"])
    except Exception as e:
        raise ValueError(f"Could not validate profile: {str(e)}") from e


def read_excel(filepath: Path, sheet_names: list[str]) -> dict[str, DataFrame]:
    sheets: dict[str, DataFrame] = pandas.read_excel(filepath, sheet_name=sheet_names)  # type: ignore sheet_name argument does accepts a list of strings

    for sheet, df in sheets.items():
        utils.lower_df_columns(df)
        utils.lower_df_strdata(df)
        df = df.drop(labels="checksum", axis="columns", errors="ignore").dropna(
            axis="columns", how="all"
        )

        if "segment" in df.columns:
            segment_map = {
                key: cat_size.value for key, cat_size in constants.CAT_SIZE_MAP.items()
            }
            df["segment"] = df["segment"].replace(segment_map)
            ...
        if "fuel" in df.columns and sheet != "fuel":
            # fuel_map = {key: value.name for key, value in etl.FUEL_COMPAT_MAP.items()}
            # df["fuel"] = df["fuel"].replace(fuel_map)
            values = df["fuel"].map(constants.FUEL_COMPAT_MAP)
            df["fuel"] = values.apply(lambda x: x.name)
            df["fuel_dsc"] = values.apply(lambda x: x.description)

        sheets[sheet] = df

    return sheets


def factorize_aadt(df: DataFrame) -> DataFrame:
    categories = list(CATEGORIES.intersection(df.columns))
    return (
        df[categories]
        .multiply(df["aadt"], axis="index")
        .assign(**{"segment type": df["segment type"]})
    )


def contract_engine_tech(df: DataFrame) -> DataFrame:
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
    return pandas.concat([first, second, third])


def merge(sheets: dict[str, DataFrame]) -> DataFrame:
    road_classes = [
        "motorway",
        "motorway link",
        "trunk",
        "trunk link",
        "primary",
        "primary link",
        "secondary",
        "secondary link",
        "tertiary",
        "tertiary link",
        "residential",
        "road",
        "unclassified",
    ]
    aadt = sheets["aadt"]
    model = sheets["model"]
    aadt = factorize_aadt(aadt)
    aadt = __transpose(aadt)

    dfs: list[DataFrame] = []
    for road_class in road_classes:
        df = aadt[["category", road_class]].rename(columns={road_class: "aadt"})
        df["road_class_name"] = road_class
        dfs.append(df)

    df = pandas.concat(dfs).reset_index(drop=True).merge(model, on="category")
    df["aadt"] = df["aadt"] * df["distribution"]

    return df.drop("distribution", axis="columns")


def __transpose(df: DataFrame) -> DataFrame:
    return (
        df.set_index("segment type")
        .transpose()
        .rename_axis("category")
        .rename_axis(None, axis="columns")
        .reset_index()
    )


def get_tier3_profile_model(sheets: dict[str, DataFrame]) -> DataFrame:
    aadt = factorize_aadt(sheets["aadt"])
    engine_tech = contract_engine_tech(sheets["engine_tech"])
    model = sheets["model"]
    cold_dist = sheets["cold_dist"]

    segment_types = list(aadt["segment type"])

    # Add engine tech distribution to model
    model = model.merge(
        engine_tech, on=["category", "segment", "fuel", "euro standard"], how="outer"
    )
    model["tech"].fillna(constants.UNKNOWN_ENGINE_TECH.name, inplace=True)

    # Factorize engine tech distribution
    dist = model["distribution"] * model["tech share"]
    model["distribution"] = dist.fillna(model["distribution"])

    # Transpose AADT table
    aadt = __transpose(aadt)

    # Factorize road classes
    model = model.merge(aadt, on=["category"])
    model[segment_types] = model[segment_types].multiply(
        model["distribution"], axis="index"
    )
    model["engine condition"] = "hot"

    # Compute cold engine distributions
    cold_segment_types = list(cold_dist["segment type"])
    cold_dist = __transpose(cold_dist)
    cold_dist = cold_dist.merge(
        model[["category", "fuel", "segment", "euro standard", "tech"]], on="category"
    )
    cold_dist[cold_segment_types] = cold_dist[cold_segment_types].multiply(
        model[cold_segment_types], axis="index"
    )
    cold_dist["engine condition"] = "cold"

    # Add cold engine distributions to the model
    model = pandas.concat([model, cold_dist])
    model[segment_types] = model[segment_types].fillna(0)

    # Export model columns
    export_columns = [
        "category",
        "fuel",
        "fuel_dsc",
        "segment",
        "euro standard",
        "tech",
        "engine condition",
    ] + segment_types
    return model[export_columns]
