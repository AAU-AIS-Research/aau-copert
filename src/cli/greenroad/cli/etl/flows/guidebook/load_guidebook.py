from pathlib import Path
from greenroad.cli.etl.dims import (
    CategoryDim,
    FuelDim,
    PollutantDim,
    PollutantSourceDim,
    ReferenceDim,
    SectorDim,
    TableDim,
    TierTypeDim,
    UnitDim,
    TechnologyDim,
    CatSizeDim,
)
from greenroad.cli.etl.facts import GuidebookFact
from pygrametl import ConnectionWrapper


from .transform import transform


def __remove_batch(conn: ConnectionWrapper, batch_no: int):
    sql = "delete from fact_guidebook where batch_no = %s;"
    conn.execute(sql, [batch_no])


# TODO: Ensure that no duplicate fact row can exist
def load(filepath: Path, conn: ConnectionWrapper, batch_no: int):
    __remove_batch(conn, batch_no)

    fuel_dim = FuelDim("dim_fuel")
    sectorDim = SectorDim("dim_sector")
    categoryDim = CategoryDim("dim_category")
    tierTypeDim = TierTypeDim("dim_tier_type")
    tableDim = TableDim("dim_table")
    unit_dim = UnitDim("dim_unit")
    pollutant_dim = PollutantDim("dim_pollutant")
    ref_dim = ReferenceDim("dim_ref")
    pollutant_source_dim = PollutantSourceDim("dim_pollutant_src")
    tech_dim = TechnologyDim("dim_technology")
    cat_size_dim = CatSizeDim("dim_cat_size")
    guidebook_fact = GuidebookFact("fact_guidebook")

    for row in transform(filepath):
        row["batch_no"] = batch_no
        row["fuel_no"] = fuel_dim.lookup(row, namemapping={"fuel_name": "Fuel"})
        row["sector_no"] = sectorDim.ensure(row, namemapping={"sector_name": "Sector"})

        row["category_no"] = categoryDim.lookup(
            row,
            namemapping={"category_name": "Technology"},
        )

        row["tier_type_no"] = tierTypeDim.ensure(row)
        row["table_no"] = tableDim.ensure(row)
        row["unit_no"] = unit_dim.ensure(row, namemapping={"unit_name": "Unit"})
        row["pollutant_no"] = pollutant_dim.ensure(
            row, namemapping={"pollutant_name": "Pollutant", "dsc": "pollutant_dsc"}
        )
        row["ref_no"] = ref_dim.ensure(row, namemapping={"ref_name": "Reference"})
        row["pollutant_src_no"] = pollutant_source_dim.ensure(
            row,
            namemapping={"src_name": "Pollutant_src", "dsc": "pollutant_src_dsc"},
        )
        row["tech_no"] = tech_dim.lookup(row)
        row["cat_size_no"] = cat_size_dim.lookup(row)

        guidebook_fact.insert(
            row,
            namemapping={
                "value": "Value",
                "value_lower": "CI_lower",
                "value_upper": "CI_upper",
            },
        )
