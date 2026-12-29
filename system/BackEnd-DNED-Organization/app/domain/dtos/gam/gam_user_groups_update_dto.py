from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class GamUserGroupsUpdateDto(BaseModel):
    add: Optional[List[str]] = None
    remove: Optional[List[str]] = None
    role: Optional[str] = None

    model_config = ConfigDict(from_attributes=True, extra="allow")
