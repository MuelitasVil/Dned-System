"""Public organizational API routes for GAM exports."""

from fastapi import APIRouter, Request
from app.domain.dtos.gam.operation_dto import (
    GamExportResponse,
)

from app.clients.gam.gam_export_client import GamExportClient

router = APIRouter(prefix="/gam/exports", tags=["GAM Exports"])


@router.post(
    "/headquarters/{cod_headquarters}/{cod_period}",
    response_model=GamExportResponse,
)
async def export_for_headquarters(
    cod_headquarters: str,
    cod_period: str,
    request: Request,
) -> GamExportResponse:
    return await GamExportClient.export_headquarters(
        cod_headquarters,
        cod_period,
        request,
    )
