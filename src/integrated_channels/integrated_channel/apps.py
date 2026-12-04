"""
Enterprise Integrated Channel Django application initialization.
"""

from django.apps import AppConfig


class IntegratedChannelConfig(AppConfig):
    """
    Configuration for the Enterprise Integrated Channel Django application.
    """

    # Registers this app as an Open edX plugin, so that the platform installs it
    # whenever edx-enterprise is installed. See the entry points in pyproject.toml.
    plugin_app: dict = {}
    name = 'integrated_channels.integrated_channel'
    verbose_name = "Enterprise Integrated Channels"

    # TODO: We should move these integrated-channel-specific retirement handlers to the edx-integrated-channels repo
    # and use `channel_integrations.integrated_channel` instead of `integrated_channels.integrated_channel`
    def ready(self):
        """
        Perform one-time initialization: connect signal handlers.
        """
        import integrated_channels.integrated_channel.signals  # noqa: F401  pylint: disable=import-outside-toplevel,unused-import
