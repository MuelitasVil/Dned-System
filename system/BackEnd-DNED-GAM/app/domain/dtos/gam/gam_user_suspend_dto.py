from typing import Optional

from pydantic import BaseModel, ConfigDict


class GamUserSuspendDto(BaseModel):
    suspend: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True, extra="allow")
