from typing import Any, Dict, Iterable, Protocol


class RoadEmissionCalculator(Protocol):
    def calculate(self, profile_id: str, map_id: str) -> Iterable[Dict[str, Any]]:
        ...
