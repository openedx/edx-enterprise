"""
Enterprise Integrated Channel Cornerstone Django application initialization.
"""

from django.apps import AppConfig


class CornerstoneConfig(AppConfig):
    """
    Configuration for the Enterprise Integrated Channel Cornerstone Django application.
    """

    # Registers this app as an Open edX plugin, so that the platform installs it
    # whenever edx-enterprise is installed. See the entry points in pyproject.toml.
    plugin_app: dict = {}
    name = 'integrated_channels.cornerstone'
    verbose_name = "Enterprise Cornerstone Integration"
