from pydantic import BaseModel

class MapDto(BaseModel):
    map_name: str
    routable: bool
    has_geoms: bool
