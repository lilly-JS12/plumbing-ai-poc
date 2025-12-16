from pydantic import BaseModel
from typing import List

class Component(BaseModel):
    id: str
    type: str
    cost: float

class Relationship(BaseModel):
    from_node: str
    to_node: str

class Elevation(BaseModel):
    tag: str
    location: str

class PlumbingResponse(BaseModel):
    components: List[Component]
    flow_relationships: List[Relationship]
    pipe_elevations: List[Elevation]
    total_cost: float
