"""
Tests for the package version lookup after the edx-enterprise -> 2u-enterprise rename.
"""
from importlib.metadata import version

import enterprise


def test_version_matches_2u_distribution():
    """
    ``enterprise.__version__`` comes from the ``2u-enterprise`` distribution metadata.
    """
    assert enterprise.__version__ == version("2u-enterprise")
    assert enterprise.__version__ != "0.0.0"
