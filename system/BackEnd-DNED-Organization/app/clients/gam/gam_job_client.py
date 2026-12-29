"""HTTP client for asynchronous jobs managed by GAM."""

from urllib.parse import quote

from fastapi import Request
from app.domain.dtos.gam.job_dto import (
    JobCreateRequest,
    JobResponse,
    JobStatusResponse,
)

from app.clients.gam.base_client import GamBaseClient


class GamJobClient:
    """Proxy the GAM jobs controller through the organizational service."""

    @staticmethod
    async def create_job(payload: JobCreateRequest, request: Request) -> JobResponse:
        return await GamBaseClient.request(
            "POST",
            "/jobs/",
            request,
            response_model=JobResponse,
            json=payload.model_dump(
                mode="json", exclude_none=True, exclude_unset=True
            ),
        )

    @staticmethod
    async def get_job(job_id: str, request: Request) -> JobStatusResponse:
        return await GamBaseClient.request(
            "GET",
            f"/jobs/{quote(job_id, safe='')}",
            request,
            response_model=JobStatusResponse,
        )
