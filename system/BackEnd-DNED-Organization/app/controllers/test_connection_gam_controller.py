"""Expose GAM connection diagnostics through the organizational API."""

from fastapi import APIRouter, Request

from app.clients.gam.test_connection_gam import (
    GamConnectionClient,
)
from app.domain.dtos.gam.gam_connection_response import GamConnectionResponse

router = APIRouter(prefix="/gam", tags=["GAM Diagnostics"])


@router.get("/test-connection", response_model=GamConnectionResponse)
async def test_gam_connection(request: Request) -> GamConnectionResponse:
    return await GamConnectionClient.test_connection(request)
