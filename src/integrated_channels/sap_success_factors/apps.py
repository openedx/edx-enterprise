"""
Enterprise Integrated Channel SAP SuccessFactors Django application initialization.
"""

from django.apps import AppConfig


class SAPSuccessFactorsConfig(AppConfig):
    """
    Configuration for the Enterprise Integrated Channel SAP SuccessFactors Django application.
    """

    # Registers this app as an Open edX plugin, so that the platform installs it
    # whenever edx-enterprise is installed. See the entry points in pyproject.toml.
    plugin_app: dict = {}
    name = 'integrated_channels.sap_success_factors'
    verbose_name = "Enterprise SAP SuccessFactors Integration"
