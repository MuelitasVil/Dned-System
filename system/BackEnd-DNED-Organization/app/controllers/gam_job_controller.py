"""Public organizational API routes for GAM-managed jobs."""

from fastapi import APIRouter, Body, Request
from app.domain.dtos.gam.job_dto import (
    JobCreateRequest,
    JobResponse,
    JobStatusResponse,
)

from app.clients.gam.gam_job_client import GamJobClient

router = APIRouter(prefix="/gam/jobs", tags=["GAM Jobs"])


@router.post("/", response_model=JobResponse)
async def create_gam_job(
    request: Request,
    payload: JobCreateRequest = Body(...),
) -> JobResponse:
    return await GamJobClient.create_job(payload, request)


@router.get("/{job_id}", response_model=JobStatusResponse)
async def get_gam_job(job_id: str, request: Request) -> JobStatusResponse:
    return await GamJobClient.get_job(job_id, request)
