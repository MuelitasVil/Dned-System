from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class GamUserLicensesUpdateDto(BaseModel):
    add: Optional[List[str]] = None
    remove: Optional[List[str]] = None

    model_config = ConfigDict(from_attributes=True, extra="allow")
