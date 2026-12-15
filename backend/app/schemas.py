from typing import Literal
from pydantic import BaseModel, Field
SceneType = Literal['service_area', 'tunnel', 'industrial_park', 'bridge']
LayerName = Literal['buildings', 'roads', 'facilities', 'green', 'water', 'bridges', 'tunnels']
class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    scene_type: SceneType
    polygon: dict
class OSMDownloadRequest(BaseModel):
    project_id: str
    polygon: dict
    layers: list[LayerName] = ['buildings','roads','facilities','green','water','bridges','tunnels']
class SceneBuildRequest(BaseModel):
    project_id: str
    scene_type: SceneType
    theme_id: str = 'realistic'
