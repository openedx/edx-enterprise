"""
URLs which the enterprise plugin injects into the LMS.

These are the same URLs which the LMS used to include itself, under the same
condition: they are only served when ``ENABLE_ENTERPRISE_INTEGRATION`` is on.
"""

from django.conf import settings
from django.urls import include, path

urlpatterns = []

if getattr(settings, 'ENABLE_ENTERPRISE_INTEGRATION', False):
    urlpatterns += [
        path('', include('enterprise.urls')),
    ]
