from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List

import geopandas
from greenroad.cli.etl.dims import HousingAreaDimension
from greenroad.cli.etl.facts import RoadFact
from greenroad.core import utils
from loguru import logger
from pygrametl import ConnectionWrapper
from pygrametl.datasources import PandasSource


def __reset(cw: ConnectionWrapper) -> None:
    query = """--sql
update public.fact_map set 
    housing_area_no = 0,
    urban = null,
    rural = null,
    highway = null;
"""
    cw.execute(query)


def __empty_table(cw: ConnectionWrapper) -> None:
    query = """--sql
delete from dims.dim_housing_area
where housing_area_no > 0;
"""
    cw.execute(query)


def __reference_road_segments(cw: ConnectionWrapper) -> None:
    query = """--sql
with area_map as (
    select seg_id, batch_no, area.housing_area_no
    from dims.dim_road_segment
    left join lateral (
        select housing_area_no
        from dims.dim_housing_area
        where st_intersects(geom_way, geom)
        order by st_area(st_intersection(geom_way, geom)) desc nulls last
        limit 1
    ) as area on true
    where area.housing_area_no is not null
)
update public.fact_map as map
set housing_area_no = amap.housing_area_no
from area_map as amap
where map.seg_id = amap.seg_id
  and map.batch_no = amap.batch_no;
"""
    cw.execute(query)


def __classify_road_segments(
    cw: ConnectionWrapper, min_city_pop: int, highway_classes: List[str]
) -> None:
    query = """--sql
update public.fact_map as map
set urban = case when (population > %(min_city_pop)s or area_type = 'holiday home area') and class_name != any(%(highway_classes)s) then true else false end,
    rural = case when (population > %(min_city_pop)s or area_type = 'holiday home area') or class_name = any(%(highway_classes)s) then false else true end,
    highway = case when class_name = any(%(highway_classes)s) then true else false end
from public.fact_map as a
    inner join dims.dim_segment_class using (class_no)
    left join dims.dim_housing_area using (housing_area_no)
where a.seg_id = map.seg_id 
  and a.batch_no = map.batch_no;
"""
    cw.execute(
        query, {"min_city_pop": min_city_pop, "highway_classes": highway_classes}
    )


def __extract(path: Path) -> Iterable[Dict[str, Any]]:
    df = geopandas.read_file(path)
    utils.lower_df_columns(df)
    return PandasSource(df)


def __transform_time(row: Dict[str, Any], col: str) -> None:
    dt = datetime.fromisoformat(row[col])
    row["change_date"] = (dt.year * 100 + dt.month) * 100 + dt.day
    row["change_time"] = (dt.hour * 100 + dt.minute) * 100 + dt.second


def __transorm_area_type(row: Dict[str, Any], col: str) -> None:
    val = row[col]
    if val == "sommerhusområde":
        val = "holiday home area"
    if val == "by":
        val = "city"

    row[col] = val


def __transform(rows: Iterable[Dict[str, Any]]) -> Iterable[Dict[str, Any]]:
    for row in rows:
        __transform_time(row, "ændret")
        __transorm_area_type(row, "undertype")

        yield row


def __load(cw: ConnectionWrapper, rows: Iterable[Dict[str, Any]]) -> None:
    housing_area_dim = HousingAreaDimension()

    housing_area_dim.drop_idxs(cw)
    for row in rows:
        housing_area_dim.ensure(
            row,
            namemapping={
                "source_id": "id",
                "area_type": "undertype",
                "area_name": "primærtnavn",
                "geom": "geometry",
                "population": "indbyggerantal",
            },
        )
    housing_area_dim.endload()
    housing_area_dim.create_idxs(cw)
    housing_area_dim.analyze(cw)


def process(
    path: Path,
    cw: ConnectionWrapper,
    highway_classes: List[str],
    min_city_pop: int,
    force: bool = False,
    skip_post: bool = False,
) -> None:
    road_fact = RoadFact()

    # Preprocessing steps
    logger.info("Resetting...")
    road_fact.drop_housing_area_no_fk(cw)
    __reset(cw)
    if force:
        logger.info("Emptying housing area table...")
        __empty_table(cw)

    # ETL
    logger.info("Running ETL tasks...")
    rows = __extract(path)
    rows = __transform(rows)
    __load(cw, rows)

    if skip_post:
        road_fact.create_housing_area_no_fk(cw)
        cw.commit()
        return

    # Postprocessing steps
    logger.info("Referring housing areas to road segments...")
    __reference_road_segments(cw)
    logger.info("Classifying road segments to urban, rural, and highway...")
    __classify_road_segments(cw, min_city_pop, highway_classes)

    road_fact.create_housing_area_no_fk(cw)
    road_fact.analyze(cw)
    cw.commit()
