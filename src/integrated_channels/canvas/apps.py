"""
Enterprise Integrated Channel Canvas Django application initialization.
"""

from django.apps import AppConfig


class CanvasConfig(AppConfig):
    """
    Configuration for the Enterprise Integrated Channel Canvas Django application.
    """

    # Registers this app as an Open edX plugin, so that the platform installs it
    # whenever edx-enterprise is installed. See the entry points in pyproject.toml.
    plugin_app: dict = {}
    name = 'integrated_channels.canvas'
    verbose_name = "Enterprise Canvas Integration"
    oauth_token_auth_path = "login/oauth2/token"
