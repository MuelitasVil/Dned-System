import json
from types import SimpleNamespace

import pytest

from app.service.gam.utils.gam_user_utils import (
    parse_user_json,
    info_user,
    _parse_groups,
    _parse_licenses,
    _matches,
    _merge_user_json,
    _normalize_update_payload
)
from app.domain.dtos.gam import GamUserUpdateDto


class TestParseUserJson:
    """Tests for parse_user_json function."""

    def test_info_user_parses_command_output(self, monkeypatch):
        sample = {
            "primaryEmail": "user@domain.com",
            "name": "Test User",
            "languages": [{"languageCode": "es", "preference": "preferred"}],
            "groups": ["group@domain.com"],
            "licenses": ["101"],
        }

        def fake_run(command, **kwargs):
            assert "user@domain.com" in command
            assert "formatjson" in command
            return SimpleNamespace(returncode=0, stdout=json.dumps(sample))

        monkeypatch.setattr(
            "app.service.gam.utils.gam_user_utils.subprocess.run", fake_run
        )
        dto = info_user("user@domain.com", quick=False)
        assert dto.settings.full_name == "Test User"
        assert dto.settings.languages == sample["languages"]
        assert dto.groups[0].email == "group@domain.com"
        assert dto.licenses[0].sku_id == "101"

    @pytest.mark.parametrize("name, expected", [
        ("Test User", "Test User"),
        ({"fullName": "Test User"}, "Test User"),
        (None, None),
    ])
    def test_parse_name_variants(self, name, expected):
        dto = parse_user_json({"primaryEmail": "user@domain.com", "name": name})
        assert dto.settings.full_name == expected
        assert json.loads(dto.raw_output)["name"] == name

    def test_parse_mixed_group_and_license_formats(self):
        sample = {
            "primaryEmail": "user@domain.com",
            "name": "Test User",
            "groups": ["group@domain.com", {"name": "Admins", "email": "admin@domain.com"}],
            "licenses": ["101", {"skuId": "202", "skuName": "Workspace"}],
        }
        dto = parse_user_json(sample)
        assert dto.groups[0].name == "group@domain.com"
        assert dto.groups[0].email == "group@domain.com"
        assert dto.groups[1].email == "admin@domain.com"
        assert dto.licenses[0].sku_id == "101"
        assert dto.licenses[1].sku_name == "Workspace"
        assert json.loads(dto.raw_output) == sample

    @pytest.mark.parametrize("data, field", [
        ("invalid", "JSON object"),
        ({"name": 123}, "name"),
        ({"groups": [123]}, r"groups\[0\]"),
        ({"licenses": [False]}, r"licenses/ licensed\[0\]"),
    ])
    def test_invalid_shapes_identify_the_field(self, data, field):
        with pytest.raises(ValueError, match=field):
            parse_user_json(data)

    def test_parse_user_json_structured_languages(self):
        languages = [
            {"languageCode": "es", "preference": "preferred"},
            {"customLanguage": "Example"},
        ]
        dto = parse_user_json({
            "primaryEmail": "user@domain.com", "languages": languages
        })
        assert dto.settings.languages == languages
        assert dto.model_dump(mode="json")["settings"]["languages"] == languages

    def test_parse_user_json_basic(self):
        sample = {
            "primaryEmail": "user@domain.com",
            "name": {
                "givenName": "Test",
                "familyName": "User",
                "fullName": "Test User"
            },
            "isAdmin": False,
            "suspended": False,
            "groups": [{"email": "group1@domain.com", "name": "Group 1"}],
            "licenses": [{"skuId": "101", "skuName": "Workspace"}]
        }
        dto = parse_user_json(sample)
        assert dto.username == "user@domain.com"
        assert dto.settings.first_name == "Test"
        assert dto.settings.last_name == "User"
        assert len(dto.groups) == 1
        assert dto.groups[0].email == "group1@domain.com"
        assert len(dto.licenses) == 1

    def test_parse_user_json_no_groups(self):
        sample = {
            "primaryEmail": "nogroup@domain.com",
            "name": {
                "givenName": "No",
                "familyName": "Group"
            }
        }
        dto = parse_user_json(sample)
        assert dto.username == "nogroup@domain.com"
        assert dto.groups == []

    def test_parse_user_json_multiple_licenses(self):
        sample = {
            "primaryEmail": "multi@domain.com",
            "licenses": [
                {"skuId": "101", "skuName": "A"},
                {"skuId": "202", "skuName": "B"}
            ]
        }
        dto = parse_user_json(sample)
        assert len(dto.licenses) == 2


class TestParseGroups:
    """Tests for _parse_groups helper."""

    @pytest.mark.parametrize("groups", [
        "group@domain.com", ["group@domain.com"],
        {"email": "group@domain.com"},
    ])
    def test_parse_group_collection_variants(self, groups):
        result = _parse_groups({"groups": groups})
        assert len(result) == 1
        assert result[0].email == "group@domain.com"

    def test_null_groups(self):
        assert _parse_groups({"groups": None}) == []

    def test_group_name_without_email(self):
        result = _parse_groups({"groups": ["Administrators"]})
        assert result[0].name == "Administrators"
        assert result[0].email is None

    def test_parse_groups_empty(self):
        result = _parse_groups({})
        assert result == []

    def test_parse_groups_with_name(self):
        data = {"groups": [{"name": "Admins", "email": "admins@domain.com"}]}
        result = _parse_groups(data)
        assert len(result) == 1
        assert result[0].name == "Admins"


class TestParseLicenses:
    """Tests for _parse_licenses helper."""

    @pytest.mark.parametrize("key", ["licenses", "licensed"])
    @pytest.mark.parametrize("licenses", ["101", ["101"], {"skuId": "101"}])
    def test_parse_license_collection_variants(self, key, licenses):
        result = _parse_licenses({key: licenses})
        assert len(result) == 1
        assert result[0].sku_id == "101"

    def test_parse_licenses_empty(self):
        result = _parse_licenses({})
        assert result == []

    def test_parse_licenses_standard(self):
        data = {"licenses": [{"skuId": "SKU123", "skuName": "Workspace Plus"}]}
        result = _parse_licenses(data)
        assert len(result) == 1
        assert result[0].sku_id == "SKU123"


class TestMatches:
    """Tests for _matches comparison helper."""

    def test_matches_same_string(self):
        assert _matches("item1", "item1") is True

    def test_matches_different_string(self):
        assert _matches("item1", "item2") is False

    def test_matches_dicts_by_email(self):
        existing = {"email": "user@domain.com", "name": "User"}
        candidate = {"email": "user@domain.com", "id": "123"}
        assert _matches(existing, candidate) is True


class TestMergeUserJson:
    """Tests for _merge_user_json intelligent merge."""

    def test_merge_scalar_replacement(self):
        curr = {"firstname": "John", "lastname": "Doe"}
        patch = {"firstname": "Jane"}
        result = _merge_user_json(curr, patch)
        # firstname maps to name.givenName
        assert result["name"]["givenName"] == "Jane"
        assert result["lastname"] == "Doe"

    def test_merge_with_add_list(self):
        curr = {"phones": [{"value": "111-1111"}]}
        patch = {"phones": {"add": [{"value": "222-2222"}]}}
        result = _merge_user_json(curr, patch)
        assert len(result["phones"]) == 2

    def test_merge_with_remove_list(self):
        curr = {
            "emails": [
                {"email": "old@domain.com"},
                {"email": "keep@domain.com"}
            ]
        }
        patch = {"emails": {"remove": [{"email": "old@domain.com"}]}}
        result = _merge_user_json(curr, patch)
        assert len(result["emails"]) == 1
        assert result["emails"][0]["email"] == "keep@domain.com"

    def test_merge_with_replace_list(self):
        curr = {"groups": [{"email": "old@domain.com"}]}
        patch = {"groups": {"replace": [{"email": "new@domain.com"}]}}
        result = _merge_user_json(curr, patch)
        assert len(result["groups"]) == 1
        assert result["groups"][0]["email"] == "new@domain.com"


class TestNormalizeUpdatePayload:
    """Tests for DTO normalization before merge."""

    def test_update_accepts_structured_languages(self):
        languages = [{"languageCode": "es", "preference": "preferred"}]
        payload = GamUserUpdateDto(languages=languages)
        assert _normalize_update_payload(payload) == {"languages": languages}

    def test_normalize_update_payload_excludes_nulls(self):
        payload = GamUserUpdateDto(
            firstname="Ana",
            lastname=None,
            recovery_email=None
        )
        result = _normalize_update_payload(payload)
        assert result == {"firstname": "Ana"}

    def test_normalize_update_payload_keeps_dynamic_fields(self):
        payload = GamUserUpdateDto(firstname="Ana", phones={
            "add": [
                {"value": "555-1234"}
            ]})
        result = _normalize_update_payload(payload)
        assert result["firstname"] == "Ana"
        assert result["phones"] == {"add": [{"value": "555-1234"}]}
