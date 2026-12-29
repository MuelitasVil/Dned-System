"""Response contracts for GAM operations without dedicated upstream DTOs."""

from pydantic import BaseModel, Field


class GamGroupOperationResponse(BaseModel):
    detail: str
    output: bool


class GamUpdateUnitsResponse(BaseModel):
    detail: str
    updated_units: int = Field(alias="cant of updaated units")


class GamExportEmail(BaseModel):
    email: str
    role: str


class GamExportResponse(BaseModel):
    detail: str
    output: tuple[
        list[GamExportEmail],
        dict[str, list[GamExportEmail]],
        dict[str, list[GamExportEmail]],
    ]
