from __future__ import annotations

from functools import cached_property
from typing import TYPE_CHECKING

from greenroad.core.errors import RoadMapError
from greenroad.core.etl.dimensions import (
    RoadClassDim,
    RoadContextDim,
    RoadGeomDimension,
    RoadMapDimension,
)
from greenroad.core.etl.facts import RoadFact
from greenroad.core.model import EmissionRoad
from greenroad.core.typing import EmissionRoadValidator

if TYPE_CHECKING:
    from greenroad.core.typing import BulkLoader, MapDataSource
    from pygrametl.tables import BulkDimension, BulkFactTable


class MapLoader:
    def __init__(self, bulk_loader: BulkLoader, emission_road_validator: EmissionRoadValidator) -> None:
        self.__bulk_loader = bulk_loader
        self.__validator = emission_road_validator

    @cached_property
    def road_fact(self) -> BulkFactTable:
        return RoadFact(
            self.__bulk_loader,
            dependencies=[
                self.road_map_dimension,
                self.road_context_dimension,
                self.road_geom_dimension,
            ],
        )

    @cached_property
    def road_geom_dimension(self) -> BulkDimension:
        return RoadGeomDimension(self.__bulk_loader)

    @cached_property
    def road_map_dimension(self) -> BulkDimension:
        return RoadMapDimension(self.__bulk_loader)

    @cached_property
    def road_class_dimension(self) -> BulkDimension:
        return RoadClassDim(self.__bulk_loader)

    @cached_property
    def road_context_dimension(self) -> BulkDimension:
        return RoadContextDim(self.__bulk_loader)

    def __validate(self, emission_road: EmissionRoad):
        try:
            self.__validator.validate(emission_road)
        except RoadMapError as e:
            raise RoadMapError(f"Road {emission_road.id} validation failed: {str(e)}") from e

    def load(self, source: MapDataSource) -> None:
        road_map_no: int = self.road_map_dimension.insert(
            {
                "map_name": source.map_id,
                "routable": source.routable,
                "has_geoms": source.has_geometries,
            }
        )

        name_mapping = {
            "road_id": "id",
            "class_name": "clazz",
            "context_name": "context",
            "road_name": "name",
        }
        for emission_road in source:
            self.__validate(emission_road)
            row = emission_road.dict()

            # Transform enums
            row["clazz"] = emission_road.clazz.value
            row["context"] = emission_road.context.value

            row["road_map_no"] = road_map_no
            row["road_geom_no"] = (
                self.road_geom_dimension.insert(row, namemapping=name_mapping)
                if source.has_geometries
                else 0
            )
            row["class_no"] = self.road_class_dimension.lookup(
                row, namemapping=name_mapping
            )
            row["road_context_no"] = self.road_context_dimension.lookup(
                row, namemapping=name_mapping
            )
            row["housing_area_no"] = 0

            self.road_fact.insert(row, namemapping=name_mapping)

        self.road_fact.endload()
