"""
Enterprise Integrated Channel Degreed Django application initialization.
"""

from django.apps import AppConfig


class DegreedConfig(AppConfig):
    """
    Configuration for the Enterprise Integrated Channel Degreed Django application.
    """

    # Registers this app as an Open edX plugin, so that the platform installs it
    # whenever edx-enterprise is installed. See the entry points in pyproject.toml.
    plugin_app: dict = {}
    name = 'integrated_channels.degreed'
    verbose_name = "Enterprise Degreed Integration"
