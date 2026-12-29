"""Geographic eligibility data models."""

import re
from typing import Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from ai_job_hunter.models.enums import GeographicScope


class GeographicEligibility(BaseModel):
    """Represent geographic restrictions stated in a job listing."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    scope: GeographicScope = GeographicScope.UNKNOWN
    allowed_countries: list[str] = Field(default_factory=list)
    allowed_regions: list[str] = Field(default_factory=list)
    excluded_countries: list[str] = Field(default_factory=list)
    excluded_regions: list[str] = Field(default_factory=list)
    evidence: str | None = None

    @field_validator("allowed_countries", "excluded_countries")
    @classmethod
    def validate_country_codes(cls, values: list[str]) -> list[str]:
        """Normalize and validate country code format."""
        normalized = []

        for value in values:
            code = value.strip().upper()

            if not re.fullmatch(r"[A-Z]{2}", code):
                raise ValueError(f"Invalid country code format: {value}")

            normalized.append(code)

        return list(dict.fromkeys(normalized))

    @field_validator("allowed_regions", "excluded_regions")
    @classmethod
    def normalize_regions(cls, values: list[str]) -> list[str]:
        """Normalize region names and remove duplicates."""
        normalized = []

        for value in values:
            region = value.strip().upper()

            if not region:
                raise ValueError("Region must not be empty")

            normalized.append(region)

        return list(dict.fromkeys(normalized))

    @model_validator(mode="after")
    def validate_geographic_consistency(self) -> Self:
        """Reject contradictory geographic restrictions."""
        country_overlap = set(self.allowed_countries) & set(self.excluded_countries)

        if country_overlap:
            raise ValueError(
                "Countries cannot be both allowed and excluded: "
                f"{sorted(country_overlap)}"
            )

        region_overlap = set(self.allowed_regions) & set(self.excluded_regions)

        if region_overlap:
            raise ValueError(
                f"Regions cannot be both allowed and excluded: {sorted(region_overlap)}"
            )

        if self.scope is GeographicScope.WORLDWIDE and any(
            (
                self.allowed_countries,
                self.allowed_regions,
                self.excluded_countries,
                self.excluded_regions,
            )
        ):
            raise ValueError("Worldwide scope cannot contain geographic restrictions")

        return self
