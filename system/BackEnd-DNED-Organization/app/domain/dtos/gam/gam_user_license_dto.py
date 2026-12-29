from typing import Optional

from pydantic import BaseModel, ConfigDict


class GamUserLicense(BaseModel):
    sku_id: Optional[str] = None
    sku_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
