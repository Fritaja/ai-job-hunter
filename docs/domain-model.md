# Domain Data Model

## Overview

The AI Job Hunter domain layer provides a normalized representation of job listings collected from external sources.

The model is designed to support deterministic data validation, future source integrations, geographic eligibility assessment, database persistence, and AI-assisted classification.

## Architecture

The domain layer consists of three modules:

| Module | Responsibility |
|---|---|
| `models/job.py` | Core normalized job listing |
| `models/enums.py` | Standardized domain enumerations |
| `models/geography.py` | Geographic restrictions and validation |

## Job Model

| Field | Type | Required |
|---|---|---|
| source | string | Yes |
| external_id | string | Yes |
| title | string | Yes |
| company | string | Yes |
| url | HTTP URL | Yes |
| location | string or null | No |
| description | string or null | No |
| work_mode | WorkMode | No |
| employment_type | EmploymentType | No |
| geographic_eligibility | GeographicEligibility | No |

Required string fields must not be empty. Unknown fields are rejected.

## Work Mode

Supported values:

- remote
- hybrid
- on_site
- unknown

The default value is `unknown`.

Remote work does not automatically imply worldwide eligibility.

## Employment Type

Supported values:

- full_time
- part_time
- contract
- internship
- temporary
- unknown

The default value is `unknown`.

## Geographic Eligibility

The GeographicEligibility model represents geographic restrictions stated in a job listing.

| Field | Type |
|---|---|
| scope | GeographicScope |
| allowed_countries | list of strings |
| allowed_regions | list of strings |
| excluded_countries | list of strings |
| excluded_regions | list of strings |
| evidence | string or null |

Supported geographic scopes:

- worldwide
- restricted
- unknown

## Validation Rules

- Country codes are normalized to uppercase.
- Country codes must contain exactly two ASCII letters after normalization.
- Region names are normalized to uppercase.
- Empty region names are rejected.
- Duplicate country and region values are removed.
- Countries cannot appear in both allowed and excluded collections.
- Regions cannot appear in both allowed and excluded collections.
- Worldwide scope cannot contain geographic restrictions.
- Unknown model fields are rejected.
- Mutable default collections are created independently.

## Serialization

All domain models support Pydantic JSON serialization, JSON deserialization, and JSON Schema generation.

## Quality Assurance

Verified development environment:

- Python 3.14.2
- macOS ARM64
- Pydantic 2.x
- Pytest
- Ruff

Verified test results:

- 95 passing automated tests
- 100% statement coverage
- 78 covered statements
- Zero missing statements
- Successful Ruff linting and formatting checks

## Known Limitations

- Country code validation checks format rather than membership in the official ISO registry.
- Geographic region membership is not implemented.
- Geographic evidence is not independently verified.
- Candidate-specific eligibility assessment is not implemented.
- Direct mutation of model collections may bypass validation.
- Employment type currently combines employment schedule and contractual arrangement into a single classification.
- JSON Schema does not express all custom runtime validation rules.
- External API integration and database persistence are not yet implemented.

## Next Development Milestone

Implement HTTP client functionality and the first external job source integration using HTTPX and the Greenhouse Job Board API.