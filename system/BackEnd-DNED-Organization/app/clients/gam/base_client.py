"""Shared HTTP transport for requests to the private GAM service."""

import httpx
from typing import TypeVar
from fastapi import HTTPException, Request
from pydantic import BaseModel, ValidationError

from app.configuration.settings import settings

ResponseDto = TypeVar("ResponseDto", bound=BaseModel)

class GamBaseClient:
    """Provide a shared, authenticated HTTP transport to GAM."""

    _client = httpx.AsyncClient(
        timeout=httpx.Timeout(120.0, connect=10.0),
        limits=httpx.Limits(
            max_connections=20,
            max_keepalive_connections=10,
        ),
    )

    @classmethod
    async def request(
        cls,
        method: str,
        path: str,
        incoming_request: Request,
        *,
        response_model: type[ResponseDto],
        params: dict | None = None,
        json: dict | None = None,
    ) -> ResponseDto:
        """Validate successful GAM responses and propagate upstream errors."""
        base_url = settings.WORKSPACE_MANAGER_URL.rstrip("/")
        target_url = f"{base_url}/{path.lstrip('/')}"
        authorization = incoming_request.headers.get("authorization")
        headers = {"Authorization": authorization} if authorization else {}

        try:
            gam_response = await cls._client.request(
                method=method,
                url=target_url,
                params=params,
                json=json,
                headers=headers,
            )
        except httpx.TimeoutException as exc:
            raise HTTPException(
                status_code=504,
                detail="GAM service request timed out",
            ) from exc
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=502,
                detail="GAM service is unavailable",
            ) from exc

        if not gam_response.is_success:
            try:
                body = gam_response.json()
            except ValueError:
                body = gam_response.text
            detail = body.get("detail", body) if isinstance(body, dict) else body
            headers = {}
            for name in ("www-authenticate", "retry-after"):
                if name in gam_response.headers:
                    headers[name] = gam_response.headers[name]
            raise HTTPException(
                status_code=gam_response.status_code,
                detail=detail,
                headers=headers,
            )

        try:
            return response_model.model_validate_json(gam_response.content)
        except ValidationError as exc:
            raise HTTPException(
                status_code=502,
                detail="GAM service returned an invalid response",
            ) from exc
