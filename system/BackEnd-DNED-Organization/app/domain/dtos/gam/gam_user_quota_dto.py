from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict


class GamUserQuotaDto(BaseModel):
    drive: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(from_attributes=True, extra="allow")
