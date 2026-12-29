from pydantic import BaseModel, ConfigDict

from app.features.detect_beats.types.time_signature import TimeSignature


class ChangeTimeSignatureRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    time_signature: TimeSignature
