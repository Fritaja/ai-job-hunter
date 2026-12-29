"""Enumerations for domain data models."""

from enum import StrEnum


class WorkMode(StrEnum):
    """Represent the working arrangement of a job."""

    REMOTE = "remote"
    HYBRID = "hybrid"
    ON_SITE = "on_site"
    UNKNOWN = "unknown"


class EmploymentType(StrEnum):
    """Represent the primary employment arrangement of a job."""

    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"
    TEMPORARY = "temporary"
    UNKNOWN = "unknown"


class GeographicScope(StrEnum):
    """Represent the geographic scope of a job listing."""

    WORLDWIDE = "worldwide"
    RESTRICTED = "restricted"
    UNKNOWN = "unknown"
