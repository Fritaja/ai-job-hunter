"""Tests for geographic eligibility models."""

import pytest
from pydantic import ValidationError

from ai_job_hunter.models.enums import GeographicScope
from ai_job_hunter.models.geography import GeographicEligibility


def test_geography_default_values() -> None:
    geo = GeographicEligibility()

    assert geo.scope is GeographicScope.UNKNOWN
    assert geo.allowed_countries == []
    assert geo.allowed_regions == []
    assert geo.excluded_countries == []
    assert geo.excluded_regions == []
    assert geo.evidence is None


def test_geography_has_independent_lists() -> None:
    first = GeographicEligibility()
    second = GeographicEligibility()

    first.allowed_countries.append("HR")

    assert first.allowed_countries == ["HR"]
    assert second.allowed_countries == []


@pytest.mark.parametrize(
    "field",
    ["allowed_countries", "excluded_countries"],
)
def test_geography_normalizes_country_codes(field: str) -> None:
    geo = GeographicEligibility.model_validate({field: [" hr ", "de", "HR", "si"]})

    assert getattr(geo, field) == ["HR", "DE", "SI"]


@pytest.mark.parametrize(
    "field",
    ["allowed_countries", "excluded_countries"],
)
@pytest.mark.parametrize(
    "value",
    ["Croatia", "123", "XYZ", "H", "", "H1"],
)
def test_geography_rejects_invalid_country_format(
    field: str,
    value: str,
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        GeographicEligibility.model_validate({field: [value]})

    errors = exc_info.value.errors()

    assert errors[0]["loc"] == (field,)
    assert errors[0]["type"] == "value_error"
    assert "Invalid country code format" in errors[0]["msg"]


@pytest.mark.parametrize(
    "field",
    ["allowed_regions", "excluded_regions"],
)
def test_geography_normalizes_regions(field: str) -> None:
    geo = GeographicEligibility.model_validate({field: [" eu ", "emea", "EU"]})

    assert getattr(geo, field) == ["EU", "EMEA"]


@pytest.mark.parametrize(
    "field",
    ["allowed_regions", "excluded_regions"],
)
@pytest.mark.parametrize("value", ["", "   "])
def test_geography_rejects_empty_regions(
    field: str,
    value: str,
) -> None:
    with pytest.raises(ValidationError, match="Region must not be empty"):
        GeographicEligibility.model_validate({field: [value]})


def test_geography_rejects_country_overlap() -> None:
    with pytest.raises(
        ValidationError,
        match="Countries cannot be both allowed and excluded",
    ):
        GeographicEligibility(
            scope=GeographicScope.RESTRICTED,
            allowed_countries=["HR", "DE"],
            excluded_countries=["hr"],
        )


def test_geography_rejects_region_overlap() -> None:
    with pytest.raises(
        ValidationError,
        match="Regions cannot be both allowed and excluded",
    ):
        GeographicEligibility(
            scope=GeographicScope.RESTRICTED,
            allowed_regions=["EU"],
            excluded_regions=["eu"],
        )


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("allowed_countries", ["HR"]),
        ("excluded_countries", ["US"]),
        ("allowed_regions", ["EU"]),
        ("excluded_regions", ["APAC"]),
    ],
)
def test_geography_rejects_worldwide_restrictions(
    field: str,
    value: list[str],
) -> None:
    with pytest.raises(
        ValidationError,
        match="Worldwide scope cannot contain geographic restrictions",
    ):
        GeographicEligibility.model_validate({"scope": "worldwide", field: value})


def test_geography_accepts_worldwide_without_restrictions() -> None:
    geo = GeographicEligibility(
        scope=GeographicScope.WORLDWIDE,
        evidence="Work from anywhere.",
    )

    assert geo.scope is GeographicScope.WORLDWIDE
    assert geo.evidence == "Work from anywhere."


def test_geography_accepts_valid_restrictions() -> None:
    geo = GeographicEligibility(
        scope=GeographicScope.RESTRICTED,
        allowed_regions=["EU"],
        excluded_countries=["HR"],
        evidence="EU applicants, excluding Croatia.",
    )

    assert geo.scope is GeographicScope.RESTRICTED
    assert geo.allowed_regions == ["EU"]
    assert geo.excluded_countries == ["HR"]


def test_geography_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError) as exc_info:
        GeographicEligibility.model_validate({"unexpected_field": "invalid"})

    assert exc_info.value.errors()[0]["type"] == "extra_forbidden"


def test_geography_json_round_trip() -> None:
    original = GeographicEligibility(
        scope=GeographicScope.RESTRICTED,
        allowed_countries=["HR", "SI"],
        evidence="Applicants from Croatia and Slovenia.",
    )

    restored = GeographicEligibility.model_validate_json(original.model_dump_json())

    assert restored == original
    assert restored.scope is GeographicScope.RESTRICTED
