from typing import Optional

from pydantic import BaseModel, ConfigDict


class GamUserOuUpdateDto(BaseModel):
    org_unit: str
    immutableous: Optional[str] = None

    model_config = ConfigDict(from_attributes=True, extra="allow")
