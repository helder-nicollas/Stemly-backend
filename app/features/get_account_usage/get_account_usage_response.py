from pydantic import BaseModel, ConfigDict


class GetAccountUsageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    musics_count: int
    storage_bytes: int
