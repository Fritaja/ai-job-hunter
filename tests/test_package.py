"""Tests for the public package interface."""

from importlib.metadata import version
from unittest.mock import patch

from ai_job_hunter import get_version


def test_get_version_matches_package_metadata() -> None:
    assert get_version() == version("ai-job-hunter")


def test_get_version_returns_string() -> None:
    assert isinstance(get_version(), str)


def test_get_version_returns_non_empty_string() -> None:
    assert get_version().strip()


def test_get_version_uses_package_metadata() -> None:
    with patch("ai_job_hunter.version", return_value="9.9.9") as mock_version:
        result = get_version()

    assert result == "9.9.9"
    mock_version.assert_called_once_with("ai-job-hunter")
