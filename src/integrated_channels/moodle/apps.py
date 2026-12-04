"""
Enterprise Integrated Channel Moodle Django application initialization.
"""

from django.apps import AppConfig


class MoodleConfig(AppConfig):
    """
    Configuration for the Enterprise Integrated Channel Moodle Django application.
    """

    # Registers this app as an Open edX plugin, so that the platform installs it
    # whenever edx-enterprise is installed. See the entry points in pyproject.toml.
    plugin_app: dict = {}
    name = 'integrated_channels.moodle'
    verbose_name = 'Enterprise Moodle Integration'
