# AI Job Hunter

An intelligent international job discovery and career intelligence platform.

## Overview

AI Job Hunter aims to simplify job discovery, geographic eligibility
verification, job matching, and application tracking.

The project is under active development.


## Current Development Status

The project currently includes:

- Python package structure and dependency management
- Pydantic-based domain data models
- Standardized work mode and employment type classifications
- Geographic restriction modeling
- Custom field and model validators
- JSON serialization and JSON Schema generation
- Automated unit and model integration tests
- Ruff linting and formatting

## Test Results

| Metric | Result |
|---|---:|
| Passing tests | 95 |
| Failed tests | 0 |
| Statement coverage | 100% |
| Covered statements | 78 |

## Technical Documentation

- [Domain Data Model](docs/domain-model.md)

## Next Milestone

HTTPX integration and the first external job collector using the Greenhouse Job Board API.

## Requirements

- Python 3.12 or newer
- Git

The current development environment uses Python 3.14.2.

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the package and development dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Usage

```python
from ai_job_hunter import get_version

print(get_version())
```

### Creating a Validated Job Listing

```python
from ai_job_hunter.models.job import Job

job = Job.model_validate(
    {
        "source": "example",
        "external_id": "12345",
        "title": "Python Developer",
        "company": "Example Company",
        "url": "https://example.com/jobs/12345",
        "work_mode": "remote",
        "employment_type": "contract",
        "geographic_eligibility": {
            "scope": "restricted",
            "allowed_countries": ["hr", "de", "si"],
            "evidence": "Applicants must reside in Croatia, Germany, or Slovenia.",
        },
    }
)

print(job.model_dump_json(indent=2))
```

The example demonstrates structured data validation, country code normalization, geographic restrictions, and JSON serialization using synthetic job data.

## Development

Run linting:

```bash
ruff check .
```

Check code formatting:

```bash
ruff format --check .
```

Run automated tests:

```bash
python -m pytest -v
```

Run tests with code coverage:

```bash
python -m pytest --cov=ai_job_hunter --cov-report=term-missing
```

## Project Structure

```text
ai-job-hunter/
├── docs/
│   └── domain-model.md
├── src/
│   └── ai_job_hunter/
│       ├── __init__.py
│       └── models/
│           ├── __init__.py
│           ├── enums.py
│           ├── geography.py
│           └── job.py
├── tests/
│   ├── test_package.py
│   ├── test_job.py
│   └── test_geography.py
├── .gitignore
├── pyproject.toml
└── README.md
```

## Roadmap

- Structured job data models
- Job source integrations
- Data validation and normalization
- Geographic eligibility verification
- Job matching
- Persistent data storage
- AI-powered analysis
- API and automation integrations

## Author

Goran Paracki

GitHub: https://github.com/Fritaja
