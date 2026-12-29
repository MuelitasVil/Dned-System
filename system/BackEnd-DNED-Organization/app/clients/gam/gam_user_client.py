"""HTTP client for GAM user operations."""

from urllib.parse import quote

from fastapi import Request
from app.domain.dtos.gam import (
    GamUserDto,
    GamUserGroupsUpdateDto,
    GamUserLicensesUpdateDto,
    GamUserOuUpdateDto,
    GamUserQuotaDto,
    GamUserSuspendDto,
    GamUserUpdateDto,
)

from app.clients.gam.base_client import GamBaseClient


class GamUserClient:
    """Proxy the GAM user controller through the organizational service."""

    @staticmethod
    async def get_user(
        email: str,
        request: Request,
        *,
        quick: bool = False,
    ) -> GamUserDto:
        return await GamBaseClient.request(
            "GET",
            f"/gam-user/{quote(email, safe='')}",
            request,
            response_model=GamUserDto,
            params={"quick": quick},
        )

    @staticmethod
    async def update_user(
        email: str,
        payload: GamUserUpdateDto,
        request: Request,
        *,
        preview: bool = False,
    ) -> GamUserDto:
        return await GamBaseClient.request(
            "PATCH",
            f"/gam-user/{quote(email, safe='')}",
            request,
            response_model=GamUserDto,
            params={"preview": preview},
            json=payload.model_dump(
                mode="json", exclude_none=True, exclude_unset=True
            ),
        )

    @staticmethod
    async def update_user_ou(
        email: str,
        payload: GamUserOuUpdateDto,
        request: Request,
        *,
        preview: bool = False,
    ) -> GamUserDto:
        return await GamBaseClient.request(
            "PATCH",
            f"/gam-user/{quote(email, safe='')}/ou",
            request,
            response_model=GamUserDto,
            params={"preview": preview},
            json=payload.model_dump(
                mode="json", exclude_none=True, exclude_unset=True
            ),
        )

    @staticmethod
    async def update_user_groups(
        email: str,
        payload: GamUserGroupsUpdateDto,
        request: Request,
    ) -> GamUserDto:
        return await GamBaseClient.request(
            "PATCH",
            f"/gam-user/{quote(email, safe='')}/groups",
            request,
            response_model=GamUserDto,
            json=payload.model_dump(
                mode="json", exclude_none=True, exclude_unset=True
            ),
        )

    @staticmethod
    async def update_user_licenses(
        email: str,
        payload: GamUserLicensesUpdateDto,
        request: Request,
    ) -> GamUserDto:
        return await GamBaseClient.request(
            "POST",
            f"/gam-user/{quote(email, safe='')}/licenses",
            request,
            response_model=GamUserDto,
            json=payload.model_dump(
                mode="json", exclude_none=True, exclude_unset=True
            ),
        )

    @staticmethod
    async def get_user_quota(email: str, request: Request) -> GamUserQuotaDto:
        return await GamBaseClient.request(
            "POST",
            f"/gam-user/{quote(email, safe='')}/quota",
            request,
            response_model=GamUserQuotaDto,
        )

    @staticmethod
    async def suspend_user(
        email: str,
        payload: GamUserSuspendDto,
        request: Request,
    ) -> GamUserDto:
        return await GamBaseClient.request(
            "POST",
            f"/gam-user/{quote(email, safe='')}/suspend",
            request,
            response_model=GamUserDto,
            json=payload.model_dump(
                mode="json", exclude_none=True, exclude_unset=True
            ),
        )

    @staticmethod
    async def activate_user(
        email: str,
        payload: GamUserSuspendDto,
        request: Request,
    ) -> GamUserDto:
        return await GamBaseClient.request(
            "POST",
            f"/gam-user/{quote(email, safe='')}/activate",
            request,
            response_model=GamUserDto,
            json=payload.model_dump(
                mode="json", exclude_none=True, exclude_unset=True
            ),
        )
