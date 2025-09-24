from abc import ABC, abstractmethod
from typing import Dict, Optional

from pandas import DataFrame

from .base_profile_validator import BaseProfileValidator


class BaseProfileLoader(ABC):
    def __init__(self, profile_validator: BaseProfileValidator) -> None:
        self._validator = profile_validator
        self._road_classes = [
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

    @abstractmethod
    def load(self, name: str, description: Optional[str], sheets: Dict[str, DataFrame]):
        raise NotImplementedError()
