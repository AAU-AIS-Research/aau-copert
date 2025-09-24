from greenroad.core.errors import RoadMapError
from greenroad.core.model import RoadClasses, EmissionRoad
from greenroad.core.typing import EmissionRoadValidator
from typing import cast


class DefaultEmissionRoadValidator(EmissionRoadValidator):
    def __init__(self, tolerance: float = 0.00001):
        self.__tolerance = tolerance
        self._road_classes: set[str] = {r.value for r in RoadClasses}

    @property
    def tolerance(self) -> float:
        return self.__tolerance

    def validate(self, road: EmissionRoad):
        self._validate_aadt(road)
        self._validate_speed(road)
        self._validate_share(road)
        self._validate_length(road)

    def _validate_road_classes(self, road: EmissionRoad):
        if road.clazz not in self._road_classes:
            raise RoadMapError(f"Road class '{road.clazz}' does not exist")

    def _validate_aadt(self, road: EmissionRoad):
        aadts = [road.off_peak_aadt, road.morning_peak_aadt, road.afternoon_peak_aadt]
        if all(aadt is None for aadt in aadts):
            return
        if any(aadt is None for aadt in aadts):
            raise RoadMapError("Cannot mix AADT values with none")
        
        aadts = cast(list[int], aadts)
        if any(aadt < 0 for aadt in aadts):
            raise RoadMapError("AADT cannot be negative")

    def _validate_speed(self, road: EmissionRoad):
        speeds = [road.off_peak_speed, road.morning_peak_speed, road.afternoon_peak_speed]
        if all(speed is None for speed in speeds):
            return
        if any(speed is None for speed in speeds):
            raise RoadMapError("Cannot mix speed values with none")

        speeds = cast(list[float], speeds)

        if any(speed < 0 for speed in speeds):
            raise RoadMapError("Speed cannot be negative")

    def _validate_share(self, road: EmissionRoad) -> None:
        shares = [road.pc_share, road.lcv_share, road.hdv_share, road.bus_share, road.l_cat_share]
        if all(share is None for share in shares):
            return
        if any(share is None for share in shares):
            raise RoadMapError("Cannot mix share values (passenger car, light commercial vehicles, etc.) with none")

        shares = cast(list[float], shares)

        error = abs(sum(shares) - 1)
        if error > self.tolerance:
            raise RoadMapError(f"Shares must sum up to approximately 1 +- {self.tolerance}")
        if any(share > 1 or share < 0 for share in shares):
            raise RoadMapError("Vehicle category share must be within range [0, 1]")

    @staticmethod
    def _validate_length(road: EmissionRoad):
        if road.length <= 0:
            raise RoadMapError("Road length must be greater than 0")
