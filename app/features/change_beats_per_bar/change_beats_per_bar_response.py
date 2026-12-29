from pydantic import BaseModel


class ChangeBeatsPerBarResponse(BaseModel):
    beats_per_bar: int
    downbeats: list[float]
