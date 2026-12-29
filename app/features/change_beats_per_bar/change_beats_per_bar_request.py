from pydantic import BaseModel, ConfigDict, Field


class ChangeBeatsPerBarRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Com 1, toda batida abre um compasso, e todo clique é forte.
    beats_per_bar: int = Field(ge=1, le=12)
