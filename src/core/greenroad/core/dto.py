from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class ProfileMeta(BaseModel):
    no: int
    id: str
    description: Optional[str]


class MonthlyTemperature(BaseModel):
    month: int
    max_temp: float
    min_temp: float
    avg_temp: float


class FuelBlend(BaseModel):
    name: str
    energy_content: float
    h_to_c: float
    o_to_c: float
    density: float
    s: float
    pb: float
    cd: float
    cu: float
    cr: float
    ni: float
    se: float
    zn: float
    hg: float
    arsenic: float
