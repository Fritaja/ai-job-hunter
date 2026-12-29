"""Core job data model."""

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from ai_job_hunter.models.enums import EmploymentType, WorkMode
from ai_job_hunter.models.geography import GeographicEligibility


class Job(BaseModel):
    """Represent a normalized job listing."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    source: str = Field(min_length=1)
    external_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    company: str = Field(min_length=1)
    url: HttpUrl
    location: str | None = None
    description: str | None = None
    work_mode: WorkMode = WorkMode.UNKNOWN
    employment_type: EmploymentType = EmploymentType.UNKNOWN
    geographic_eligibility: GeographicEligibility = Field(
        default_factory=GeographicEligibility
    )
