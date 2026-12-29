"""Tests for the core job data model."""

import pytest
from pydantic import ValidationError

from ai_job_hunter.models.enums import (
    EmploymentType,
    GeographicScope,
    WorkMode,
)
from ai_job_hunter.models.geography import GeographicEligibility
from ai_job_hunter.models.job import Job


@pytest.fixture
def valid_job_data() -> dict[str, str]:
    """Return valid job listing data."""
    return {
        "source": "greenhouse",
        "external_id": "12345",
        "title": "Junior Python Developer",
        "company": "Example Company",
        "url": "https://example.com/jobs/12345",
    }


def test_create_valid_job(valid_job_data: dict[str, str]) -> None:
    job = Job.model_validate(valid_job_data)

    assert job.source == "greenhouse"
    assert job.external_id == "12345"
    assert job.title == "Junior Python Developer"
    assert job.company == "Example Company"
    assert str(job.url) == "https://example.com/jobs/12345"


def test_optional_fields_default_to_none(
    valid_job_data: dict[str, str],
) -> None:
    job = Job.model_validate(valid_job_data)

    assert job.location is None
    assert job.description is None


def test_job_strips_whitespace(valid_job_data: dict[str, str]) -> None:
    valid_job_data["title"] = "  Junior Python Developer  "

    job = Job.model_validate(valid_job_data)

    assert job.title == "Junior Python Developer"


@pytest.mark.parametrize(
    "field",
    ["source", "external_id", "title", "company"],
)
@pytest.mark.parametrize("value", ["", "   "])
def test_job_rejects_empty_required_fields(
    valid_job_data: dict[str, str],
    field: str,
    value: str,
) -> None:
    valid_job_data[field] = value

    with pytest.raises(ValidationError) as exc_info:
        Job.model_validate(valid_job_data)

    errors = exc_info.value.errors()

    assert errors[0]["loc"] == (field,)
    assert errors[0]["type"] == "string_too_short"


@pytest.mark.parametrize(
    ("url", "error_type"),
    [
        ("invalid-url", "url_parsing"),
        ("ftp://example.com/jobs/12345", "url_scheme"),
        ("", "url_parsing"),
    ],
)
def test_job_rejects_invalid_url(
    valid_job_data: dict[str, str],
    url: str,
    error_type: str,
) -> None:
    valid_job_data["url"] = url

    with pytest.raises(ValidationError) as exc_info:
        Job.model_validate(valid_job_data)

    errors = exc_info.value.errors()

    assert errors[0]["loc"] == ("url",)
    assert errors[0]["type"] == error_type


def test_job_rejects_unknown_fields(valid_job_data: dict[str, str]) -> None:
    valid_job_data["unknown_field"] = "unexpected value"

    with pytest.raises(ValidationError):
        Job.model_validate(valid_job_data)


@pytest.mark.parametrize(
    "field",
    ["source", "external_id", "title", "company", "url"],
)
def test_job_rejects_missing_required_fields(
    valid_job_data: dict[str, str],
    field: str,
) -> None:
    del valid_job_data[field]

    with pytest.raises(ValidationError) as exc_info:
        Job.model_validate(valid_job_data)

    errors = exc_info.value.errors()

    assert errors[0]["loc"] == (field,)
    assert errors[0]["type"] == "missing"


def test_job_accepts_optional_fields(
    valid_job_data: dict[str, str],
) -> None:
    valid_job_data["location"] = "Croatia"
    valid_job_data["description"] = "Develop Python applications."

    job = Job.model_validate(valid_job_data)

    assert job.location == "Croatia"
    assert job.description == "Develop Python applications."


def test_job_json_round_trip(
    valid_job_data: dict[str, str],
) -> None:
    original_job = Job.model_validate(valid_job_data)

    json_data = original_job.model_dump_json()

    restored_job = Job.model_validate_json(json_data)

    assert restored_job == original_job


def test_job_schema_required_fields() -> None:
    schema = Job.model_json_schema()

    expected_fields = {
        "source",
        "external_id",
        "title",
        "company",
        "url",
    }

    assert set(schema["required"]) == expected_fields


def test_job_schema_forbids_extra_fields() -> None:
    schema = Job.model_json_schema()

    assert schema["additionalProperties"] is False


@pytest.mark.parametrize(
    "field",
    ["source", "external_id", "title", "company"],
)
def test_job_schema_string_constraints(field: str) -> None:
    schema = Job.model_json_schema()

    property_schema = schema["properties"][field]

    assert property_schema["type"] == "string"
    assert property_schema["minLength"] == 1


def test_job_schema_url_format() -> None:
    schema = Job.model_json_schema()

    url_schema = schema["properties"]["url"]

    assert url_schema["type"] == "string"
    assert url_schema["format"] == "uri"


@pytest.mark.parametrize("field", ["location", "description"])
def test_job_schema_nullable_fields(field: str) -> None:
    schema = Job.model_json_schema()

    property_schema = schema["properties"][field]

    allowed_types = {item["type"] for item in property_schema["anyOf"]}

    assert allowed_types == {"string", "null"}
    assert property_schema["default"] is None
    assert field not in schema["required"]


def test_job_work_mode_defaults_to_unknown(
    valid_job_data: dict[str, str],
) -> None:
    job = Job.model_validate(valid_job_data)

    assert job.work_mode is WorkMode.UNKNOWN


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("remote", WorkMode.REMOTE),
        ("hybrid", WorkMode.HYBRID),
        ("on_site", WorkMode.ON_SITE),
        ("unknown", WorkMode.UNKNOWN),
    ],
)
def test_job_accepts_valid_work_mode(
    valid_job_data: dict[str, str],
    value: str,
    expected: WorkMode,
) -> None:
    valid_job_data["work_mode"] = value

    job = Job.model_validate(valid_job_data)

    assert job.work_mode is expected


@pytest.mark.parametrize(
    "value",
    ["fully_remote", "REMOTE", "remtoe", ""],
)
def test_job_rejects_invalid_work_mode(
    valid_job_data: dict[str, str],
    value: str,
) -> None:
    valid_job_data["work_mode"] = value

    with pytest.raises(ValidationError) as exc_info:
        Job.model_validate(valid_job_data)

    errors = exc_info.value.errors()

    assert errors[0]["loc"] == ("work_mode",)
    assert errors[0]["type"] == "enum"


def test_job_work_mode_json_round_trip(
    valid_job_data: dict[str, str],
) -> None:
    valid_job_data["work_mode"] = "remote"

    original_job = Job.model_validate(valid_job_data)
    json_data = original_job.model_dump_json()
    restored_job = Job.model_validate_json(json_data)

    assert restored_job == original_job
    assert restored_job.work_mode is WorkMode.REMOTE


def test_job_schema_work_mode() -> None:
    schema = Job.model_json_schema()

    work_mode_schema = schema["$defs"]["WorkMode"]
    property_schema = schema["properties"]["work_mode"]

    assert set(work_mode_schema["enum"]) == {
        "remote",
        "hybrid",
        "on_site",
        "unknown",
    }
    assert work_mode_schema["type"] == "string"
    assert property_schema["default"] == "unknown"
    assert property_schema["$ref"] == "#/$defs/WorkMode"
    assert "work_mode" not in schema["required"]


def test_job_employment_type_defaults_to_unknown(
    valid_job_data: dict[str, str],
) -> None:
    job = Job.model_validate(valid_job_data)

    assert job.employment_type is EmploymentType.UNKNOWN


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("full_time", EmploymentType.FULL_TIME),
        ("part_time", EmploymentType.PART_TIME),
        ("contract", EmploymentType.CONTRACT),
        ("internship", EmploymentType.INTERNSHIP),
        ("temporary", EmploymentType.TEMPORARY),
        ("unknown", EmploymentType.UNKNOWN),
    ],
)
def test_job_accepts_valid_employment_type(
    valid_job_data: dict[str, str],
    value: str,
    expected: EmploymentType,
) -> None:
    valid_job_data["employment_type"] = value

    job = Job.model_validate(valid_job_data)

    assert job.employment_type is expected


@pytest.mark.parametrize(
    "value",
    ["FULL_TIME", "full-time", "invalid", ""],
)
def test_job_rejects_invalid_employment_type(
    valid_job_data: dict[str, str],
    value: str,
) -> None:
    valid_job_data["employment_type"] = value

    with pytest.raises(ValidationError) as exc_info:
        Job.model_validate(valid_job_data)

    errors = exc_info.value.errors()

    assert errors[0]["loc"] == ("employment_type",)
    assert errors[0]["type"] == "enum"


def test_job_employment_type_json_round_trip(
    valid_job_data: dict[str, str],
) -> None:
    valid_job_data["employment_type"] = "contract"

    original_job = Job.model_validate(valid_job_data)
    json_data = original_job.model_dump_json()
    restored_job = Job.model_validate_json(json_data)

    assert restored_job == original_job
    assert restored_job.employment_type is EmploymentType.CONTRACT


def test_job_schema_employment_type() -> None:
    schema = Job.model_json_schema()

    employment_schema = schema["$defs"]["EmploymentType"]
    property_schema = schema["properties"]["employment_type"]

    assert set(employment_schema["enum"]) == {
        "full_time",
        "part_time",
        "contract",
        "internship",
        "temporary",
        "unknown",
    }
    assert employment_schema["type"] == "string"
    assert property_schema["default"] == "unknown"
    assert property_schema["$ref"] == "#/$defs/EmploymentType"
    assert "employment_type" not in schema["required"]


def test_job_default_geographic_eligibility(
    valid_job_data: dict[str, str],
) -> None:
    job = Job.model_validate(valid_job_data)

    assert isinstance(
        job.geographic_eligibility,
        GeographicEligibility,
    )
    assert job.geographic_eligibility.scope is GeographicScope.UNKNOWN


def test_job_accepts_nested_geographic_eligibility(
    valid_job_data: dict[str, str],
) -> None:
    job = Job.model_validate(
        {
            **valid_job_data,
            "geographic_eligibility": {
                "scope": "restricted",
                "allowed_countries": ["hr", "si"],
            },
        }
    )

    assert job.geographic_eligibility.scope is GeographicScope.RESTRICTED
    assert job.geographic_eligibility.allowed_countries == ["HR", "SI"]


def test_job_rejects_invalid_nested_geography(
    valid_job_data: dict[str, str],
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        Job.model_validate(
            {
                **valid_job_data,
                "geographic_eligibility": {
                    "allowed_countries": ["Croatia"],
                },
            }
        )

    assert exc_info.value.errors()[0]["loc"] == (
        "geographic_eligibility",
        "allowed_countries",
    )


def test_job_schema_geographic_eligibility() -> None:
    schema = Job.model_json_schema()

    property_schema = schema["properties"]["geographic_eligibility"]
    geography_schema = schema["$defs"]["GeographicEligibility"]

    assert property_schema["$ref"] == "#/$defs/GeographicEligibility"
    assert geography_schema["additionalProperties"] is False
    assert "geographic_eligibility" not in schema["required"]
