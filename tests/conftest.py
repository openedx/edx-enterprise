"""
Shared pytest fixtures for the edx-enterprise tests.
"""
import pytest
from edx_django_utils.cache import RequestCache


@pytest.fixture(autouse=True)
def clear_request_cache():
    """
    Start every test with an empty request cache, as the LMS does every request.

    The test settings don't install ``RequestCacheMiddleware``, so values cached during one test's requests, such as
    waffle flag values, would otherwise leak into later tests and hide ``override_waffle_flag``.
    """
    RequestCache.clear_all_namespaces()
