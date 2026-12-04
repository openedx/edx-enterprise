"""
Tests for how edx-enterprise registers itself as a set of Open edX plugins.
"""
import importlib
import unittest
from importlib.metadata import entry_points

import ddt
from edx_django_utils.plugins import get_plugin_apps, get_plugin_url_patterns

from django.test import override_settings

import enterprise.plugin_urls

LEGACY_INTEGRATED_CHANNELS_APPS = [
    'integrated_channels.integrated_channel',
    'integrated_channels.degreed',
    'integrated_channels.degreed2',
    'integrated_channels.sap_success_factors',
    'integrated_channels.cornerstone',
    'integrated_channels.xapi',
    'integrated_channels.blackboard',
    'integrated_channels.canvas',
    'integrated_channels.moodle',
]


@ddt.ddt
class TestPluginApps(unittest.TestCase):
    """
    Tests for the apps which the platform installs on our behalf.
    """

    @ddt.data('lms.djangoapp', 'cms.djangoapp')
    def test_platform_installs_every_app_that_enterprise_needs(self, project_type):
        """
        The enterprise app imports the legacy integrated channels models, so the
        platform has to install those apps wherever it installs enterprise.
        """
        # Plugin apps are listed as "<app name>.apps.<AppConfig class name>".
        plugin_app_names = {
            app_config_path.rsplit('.', 2)[0]
            for app_config_path in get_plugin_apps(project_type)
        }

        assert {'enterprise', 'consent', *LEGACY_INTEGRATED_CHANNELS_APPS} <= plugin_app_names

    @ddt.data('lms.djangoapp', 'cms.djangoapp')
    def test_entry_point_names_are_namespaced(self, project_type):
        """
        Entry point names are shared by every installed plugin, and the standalone
        channel_integrations plugin has apps with the same short names as ours.
        """
        names = {
            entry_point.name
            for entry_point in entry_points(group=project_type)
            if entry_point.value.startswith('integrated_channels.')
        }

        assert names == set(LEGACY_INTEGRATED_CHANNELS_APPS)


class TestPluginUrls(unittest.TestCase):
    """
    Tests for the URLs which the enterprise plugin injects into the LMS.
    """

    def _reload_urlpatterns(self):
        """Re-evaluate the plugin URL module under the current settings."""
        return importlib.reload(enterprise.plugin_urls).urlpatterns

    def tearDown(self):
        super().tearDown()
        importlib.reload(enterprise.plugin_urls)

    @override_settings(ENABLE_ENTERPRISE_INTEGRATION=True)
    def test_includes_enterprise_urls_when_enabled(self):
        urlpatterns = self._reload_urlpatterns()

        assert len(urlpatterns) == 1
        assert urlpatterns[0].urlconf_name.__name__ == 'enterprise.urls'

    @override_settings(ENABLE_ENTERPRISE_INTEGRATION=False)
    def test_no_urls_when_disabled(self):
        assert self._reload_urlpatterns() == []

    def test_lms_mounts_plugin_urls_without_a_namespace(self):
        """
        Enterprise URLs have always been reversed by their bare names, so the
        plugin framework must not wrap them in a namespace.
        """
        enterprise_patterns = [
            pattern for pattern in get_plugin_url_patterns('lms.djangoapp')
            if getattr(pattern.urlconf_name, '__name__', None) == 'enterprise.plugin_urls'
        ]

        assert len(enterprise_patterns) == 1
        assert enterprise_patterns[0].namespace is None
        assert enterprise_patterns[0].pattern.regex.pattern == ''

    def test_cms_mounts_no_enterprise_urls(self):
        assert not [
            pattern for pattern in get_plugin_url_patterns('cms.djangoapp')
            if getattr(pattern.urlconf_name, '__name__', None) == 'enterprise.plugin_urls'
        ]
