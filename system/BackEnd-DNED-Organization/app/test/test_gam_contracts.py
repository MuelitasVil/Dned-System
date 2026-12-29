"""Check the organizational GAM boundary without databases or live GAM calls."""

import importlib
import json

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient


@pytest.fixture
def gateway(monkeypatch):
    for key, value in {
        "MYSQL_ROOT_PASSWORD": "test",
        "MYSQL_DATABASE": "test",
        "MYSQL_USER": "test",
        "MYSQL_PASSWORD": "test",
        "MYSQL_USER_PASSWORD": "test",
        "MYSQL_HOST": "localhost",
        "MYSQL_PORT": "3306",
        "MYSQL_ROOT": "root",
        "WORKSPACE_MANAGER_URL": "http://gam.internal",
        "SECRET_KEY": "test-only",
    }.items():
        monkeypatch.setenv(key, value)

    base = importlib.import_module("app.clients.gam.base_client")
    app = FastAPI()
    for kind in ("user", "group", "job", "export"):
        module = importlib.import_module(f"app.controllers.gam_{kind}_controller")
        app.include_router(module.router)
    app.include_router(importlib.import_module(
        "app.controllers.test_connection_gam_controller"
    ).router)

    calls = []
    reply = {"status": 200, "body": {"username": "user@example.com"}}

    def handle(request):
        calls.append(request)
        if "error" in reply:
            raise reply["error"]("Simulated transport error", request=request)
        return httpx.Response(
            reply["status"], json=reply["body"], headers=reply.get("headers")
        )

    async_client = httpx.AsyncClient(transport=httpx.MockTransport(handle))
    monkeypatch.setattr(base.GamBaseClient, "_client", async_client)
    with TestClient(app) as client:
        yield client, reply, calls
        client.portal.call(async_client.aclose)


@pytest.mark.parametrize("languages", [None, "es", [], [
    {"languageCode": "es", "preference": "preferred"},
    {"customLanguage": "Example"},
]])
def test_user_languages_and_authorization(gateway, languages):
    client, reply, calls = gateway
    reply["body"]["settings"] = {"languages": languages}
    response = client.get(
        "/gam/users/user?quick=false", headers={"Authorization": "Bearer test"}
    )
    assert response.status_code == 200
    assert response.json()["settings"]["languages"] == languages
    assert calls[0].url.path == "/gam-user/user"
    assert calls[0].url.params["quick"] == "false"
    assert calls[0].headers["authorization"] == "Bearer test"


def test_patch_keeps_dynamic_fields_and_omits_unset_values(gateway):
    client, _, calls = gateway
    payload = {"firstname": "Ana", "phones": {"add": [{"value": "123"}]}}
    response = client.patch("/gam/users/user?preview=true", json=payload)
    assert response.status_code == 200
    assert json.loads(calls[0].content) == payload
    assert calls[0].url.params["preview"] == "true"


def test_invalid_input_rejected_before_calling_gam(gateway):
    client, _, calls = gateway
    response = client.post("/gam/jobs/", json={"params": {}})
    assert response.status_code == 422
    assert calls == []


def test_connection_diagnostic_contract(gateway):
    client, reply, calls = gateway
    reply["body"] = {"detail": "GAM connection successful", "output": True}
    response = client.get("/gam/test-connection", headers={"Authorization": "Bearer test"})
    assert response.status_code == 200
    assert response.json() == reply["body"]
    assert calls[0].url.path == "/test-clients/gam-connection"
    assert calls[0].headers["authorization"] == "Bearer test"


def test_ou_requires_org_unit(gateway):
    client, _, calls = gateway
    assert client.patch("/gam/users/user/ou", json={}).status_code == 422
    assert calls == []


@pytest.mark.parametrize("status", [400, 401, 403, 404, 422, 500])
def test_upstream_errors_are_preserved(gateway, status):
    client, reply, _ = gateway
    reply.update(status=status, body={"detail": "Upstream error"},
                 headers={"WWW-Authenticate": "Bearer"})
    response = client.get("/gam/users/user")
    assert response.status_code == status
    assert response.json() == {"detail": "Upstream error"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_invalid_upstream_contract_is_bad_gateway(gateway):
    client, reply, _ = gateway
    reply["body"] = {"settings": {"languages": 123}}
    response = client.get("/gam/users/user")
    assert response.status_code == 502


@pytest.mark.parametrize("error, status", [
    (httpx.ConnectError, 502), (httpx.ReadTimeout, 504)
])
def test_transport_errors(gateway, error, status):
    client, reply, _ = gateway
    reply["error"] = error
    assert client.get("/gam/users/user").status_code == status


def test_activation_with_optional_body(gateway):
    client, _, calls = gateway
    response = client.post("/gam/users/user/activate")
    assert response.status_code == 200
    assert json.loads(calls[0].content) == {}


def test_groups_and_legacy_update_alias(gateway):
    client, reply, _ = gateway
    reply["body"] = {"detail": "Created", "output": True}
    assert client.post("/gam/groups/create-group/group").json() == reply["body"]
    reply["body"] = {"detail": "Updated", "cant of updaated units": 2}
    response = client.post("/gam/groups/update-all-units-by-headquarters",
                           json={"name_headquarters": "Bogota", "period": "2026"})
    assert response.status_code == 200
    assert response.json() == reply["body"]


def test_export_contract(gateway):
    client, reply, _ = gateway
    reply["body"] = {"detail": "Exported", "output": [
        [{"email": "user@example.com", "role": "OWNER"}], {}, {}
    ]}
    response = client.post("/gam/exports/headquarters/1/2026")
    assert response.status_code == 200
    assert response.json() == reply["body"]


def test_job_contracts(gateway):
    client, reply, calls = gateway
    job = {"id": "job-1", "process_type": "update_units_by_headquarters",
           "status": "queued", "params": {}, "priority": 0,
           "created_at": "2026-01-01T00:00:00", "updated_at": "2026-01-01T00:00:00"}
    reply["body"] = job
    response = client.post("/gam/jobs/", json={"process_type": job["process_type"], "params": {}})
    assert response.status_code == 200
    assert response.json()["id"] == "job-1"
    reply["body"] = {"job": job, "progress": None, "result": None}
    response = client.get("/gam/jobs/job-1")
    assert response.status_code == 200
    assert response.json()["job"]["id"] == "job-1"
    assert calls[-1].url.path == "/jobs/job-1"


def test_all_gam_routes_publish_response_schemas(gateway):
    client, _, _ = gateway
    paths = client.get("/openapi.json").json()["paths"]
    for path, operations in paths.items():
        for operation in operations.values():
            schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
            assert "$ref" in schema, path
