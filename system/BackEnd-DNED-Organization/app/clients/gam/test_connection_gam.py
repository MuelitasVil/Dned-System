"""HTTP client for the GAM CLI connection check."""

from fastapi import Request

from app.clients.gam.base_client import GamBaseClient
from app.domain.dtos.gam.gam_connection_response import GamConnectionResponse


class GamConnectionClient:
    @staticmethod
    async def test_connection(request: Request) -> GamConnectionResponse:
        return await GamBaseClient.request(
            "GET",
            "/test-clients/gam-connection",
            request,
            response_model=GamConnectionResponse,
        )
