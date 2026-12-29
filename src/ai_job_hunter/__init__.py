"""AI Job Hunter package."""

from importlib.metadata import version

__all__ = ["get_version"]


def get_version() -> str:
    """Return the installed AI Job Hunter version."""
    return version("ai-job-hunter")
