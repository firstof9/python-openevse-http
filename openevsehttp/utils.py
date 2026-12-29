"""Utility functions for python-openevse-http."""

import base64
import logging
import re

from awesomeversion import AwesomeVersion

_LOGGER = logging.getLogger(__name__)


def basic_auth_header(user: str, password: str) -> str:
    """Return the value of an HTTP Basic Authorization header.

    aiohttp 3.14 deprecates aiohttp.BasicAuth and the auth argument, so the
    header is built here instead, which also works on older aiohttp releases.
    """
    credentials = f"{user}:{password}".encode()
    return "Basic " + base64.b64encode(credentials).decode("ascii")


def normalize_version(version: str) -> str:
    """Normalize the version string to strip 'dev' tag."""
    if "dev" in version:
        _LOGGER.debug("Stripping 'dev' from version.")
        value = version.split(".")
        return ".".join(value[0:3])
    return version


def get_awesome_version(version: str) -> AwesomeVersion:
    """Parse and normalize the version string, returning an AwesomeVersion.

    Development and custom firmware versions (e.g. branch builds ending in a commit hash,
    or standalone 'main'/'master' builds) are normalized to 'dev' to bypass feature flags
    and version-checks.

    Non-dev version strings are normalized by extracting the first stable 'X.Y.Z' match,
    meaning pre-release, build, or other trailing tags (such as '_rc1' or '_alpha') are
    removed and not preserved in the returned version.
    """
    # Match non-numeric git branch names (e.g. 'main', 'master', 'develop', or 'feature-x_abc123456')
    # We use custom word boundary checks to avoid false positives like 'domain' matching 'main'
    # or 'webmaster' matching 'master'.
    is_dev = False
    if re.search(r"_modified$", version, re.IGNORECASE):
        is_dev = True
    elif re.search(
        r"(?:^|[^a-zA-Z0-9])(master|main)(?:[^a-zA-Z0-9]|$)", version, re.IGNORECASE
    ):
        is_dev = True
    elif re.search(r"_[a-fA-F0-9]{7,40}$", version):
        is_dev = True
    elif re.search(
        r"(?:^|[^a-zA-Z0-9])(dev|feature|fix|main|master)(?:[^a-zA-Z0-9].*?)?_[a-fA-F0-9]{6}$",
        version,
        re.IGNORECASE,
    ):
        is_dev = True

    if is_dev:
        version = "dev"
    value = normalize_version(version)
    if "dev" not in version:
        firmware_search = re.search(r"\d+\.\d+\.\d+", value)
        if firmware_search:
            value = firmware_search.group(0)
    return AwesomeVersion(value)
