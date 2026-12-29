"""Regression tests for synchronous CLI calls and response contracts."""

import asyncio
import importlib

import pytest
from fastapi import HTTPException


@pytest.fixture
def modules(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    for key in ("DNED_ORGANIZATION", "SECRET_KEY", "JOBS_DB_HOST",
                "JOBS_DB_PORT", "JOBS_DB_USER", "JOBS_DB_PASSWORD", "JOBS_DB_NAME"):
        monkeypatch.setenv(key, "test")
    return (
        importlib.import_module("app.controllers.test_controller"),
        importlib.import_module("app.controllers.gam_group_controller"),
    )


def test_connection_accepts_sync_boolean(modules, monkeypatch):
    controller, _ = modules
    monkeypatch.setattr(controller.GamClient, "test_connection", lambda: True)
    assert controller.test_gam_connection() == {
        "detail": "GAM connection successful", "output": True
    }


def test_connection_propagates_failure(modules, monkeypatch):
    controller, _ = modules

    def fail():
        raise RuntimeError("CLI failed")

    monkeypatch.setattr(controller.GamClient, "test_connection", fail)
    with pytest.raises(HTTPException) as error:
        controller.test_gam_connection()
    assert error.value.status_code == 500
    assert error.value.detail == "CLI failed"


def test_owner_call_matches_service_signature(modules, monkeypatch):
    _, controller = modules
    calls = []

    def add_owner(user_email, group_email):
        calls.append((user_email, group_email))
        return True

    monkeypatch.setattr(controller.GamGroupService, "add_user_owener_to_group", add_owner)
    result = controller.add_owner_to_gam_group("user@example.com", "group@example.com", "OWNER")
    assert result["output"] is True
    assert calls == [("user@example.com", "group@example.com")]


def test_export_without_headquarters_has_empty_collections(modules, monkeypatch):
    exporter = importlib.import_module("app.service.use_cases.get_list_organization_v2")

    async def empty(*args):
        return []

    monkeypatch.setattr(exporter, "get_headquarters_emails", empty)
    assert asyncio.run(exporter.generate_for_headquarters("1", "2026")) == ([], {}, {})
