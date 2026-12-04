"""
Enterprise Integrated Channel Blackboard Django application initialization.
"""

from django.apps import AppConfig

CHANNEL_NAME = 'integrated_channels.blackboard'
VERBOSE_NAME = 'Enterprise Blackboard Integration'
BRIEF_CHANNEL_NAME = 'blackboard'


class BlackboardConfig(AppConfig):
    """
    Configuration for the Enterprise Integrated Channel Blackboard Django application.
    """

    # Registers this app as an Open edX plugin, so that the platform installs it
    # whenever edx-enterprise is installed. See the entry points in pyproject.toml.
    plugin_app: dict = {}
    name = CHANNEL_NAME
    verbose_name = VERBOSE_NAME
    oauth_token_auth_path = "learn/api/public/v1/oauth2/token"
    brief_channel_name = BRIEF_CHANNEL_NAME
