"""HTTP client for GAM export operations."""

from urllib.parse import quote

from fastapi import Request
from app.domain.dtos.gam.operation_dto import (
    GamExportResponse,
)

from app.clients.gam.base_client import GamBaseClient


class GamExportClient:
    """Proxy the GAM exports controller through the organizational service."""

    @staticmethod
    async def export_headquarters(
        cod_headquarters: str,
        cod_period: str,
        request: Request,
    ) -> GamExportResponse:
        return await GamBaseClient.request(
            "POST",
            "/exports/headquarters/"
            f"{quote(cod_headquarters, safe='')}/"
            f"{quote(cod_period, safe='')}",
            request,
            response_model=GamExportResponse,
        )
