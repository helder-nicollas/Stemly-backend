from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

Volume = Annotated[float, Field(ge=0, le=1)]


class DownloadMixRequest(BaseModel):
    """Os volumes do player: 0 é sem som, e 1 é o máximo."""

    # Um nome de faixa errado vira erro, em vez de ser ignorado.
    model_config = ConfigDict(extra="forbid")

    vocals: Volume = 1
    drums: Volume = 1
    bass: Volume = 1
    other: Volume = 1
