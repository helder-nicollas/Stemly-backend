from pydantic import BaseModel

from app.features.detect_beats.types.time_signature import TimeSignature


class ChangeTimeSignatureResponse(BaseModel):
    time_signature: TimeSignature
    downbeats: list[float]
