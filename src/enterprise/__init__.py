"""
Enterprise features for the Open edX platform (distributed as 2u-enterprise).
"""
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as get_version

# The distribution was renamed edx-enterprise -> 2u-enterprise; the import package
# is still ``enterprise``. Try the new name first, then the old one, so a stale
# install of the old name can't crash LMS/CMS startup.
DISTRIBUTION_NAMES = ("2u-enterprise", "edx-enterprise")


def _get_installed_version():
    """Return the installed version of this package under its current or former name."""
    for name in DISTRIBUTION_NAMES:
        try:
            return get_version(name)
        except PackageNotFoundError:
            continue
    return "0.0.0"


__version__ = _get_installed_version()
