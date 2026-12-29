"""Response DTO for the GAM connection diagnostic."""

from pydantic import BaseModel


class GamConnectionResponse(BaseModel):
    detail: str
    output: bool
