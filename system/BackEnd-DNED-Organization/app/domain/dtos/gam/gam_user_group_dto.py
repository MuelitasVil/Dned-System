from typing import Optional

from pydantic import BaseModel, ConfigDict


class GamUserGroup(BaseModel):
    name: str
    email: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
