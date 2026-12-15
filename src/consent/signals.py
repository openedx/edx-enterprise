"""
Django signal handlers for the consent module.
"""
from logging import getLogger

from consent.models import DataSharingConsent

logger = getLogger(__name__)

try:
    from openedx.core.djangoapps.user_api.accounts.signals import USER_RETIRE_LMS_CRITICAL
except ImportError:
    USER_RETIRE_LMS_CRITICAL = None


def retire_users_data_sharing_consent(sender, user, retired_username, **kwargs):  # pylint: disable=unused-argument
    """
    Handle USER_RETIRE_LMS_CRITICAL signal: retire DataSharingConsent username records.

    Idempotent: only updates records where username hasn't already been changed to the retired value.
    """
    if user.username != retired_username:
        # No usernames in the log: it would map the learner's original username to the retired one.
        logger.info("Retiring DataSharingConsent username records for lms_user_id=%s", user.id)
    DataSharingConsent.objects.filter(
        username=user.username,
    ).exclude(
        username=retired_username,
    ).update(username=retired_username)


if USER_RETIRE_LMS_CRITICAL is not None:
    USER_RETIRE_LMS_CRITICAL.connect(retire_users_data_sharing_consent)
