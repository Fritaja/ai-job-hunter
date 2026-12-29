# AI Job Hunter

An intelligent international job discovery and career intelligence platform.

## Overview

AI Job Hunter aims to simplify job discovery, geographic eligibility
verification, job matching, and application tracking.

The project is under active development.

## Current Status

- Python package initialized
- Development environment configured
- Package version management implemented
- Automated testing configured
- Code linting and formatting configured
- Initial tests passing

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
├── src/
│   └── ai_job_hunter/
│       └── __init__.py
├── tests/
│   └── test_package.py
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
