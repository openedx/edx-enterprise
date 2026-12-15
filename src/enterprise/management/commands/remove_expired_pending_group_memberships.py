"""
Management command for ensuring any pending group membership, ie memberships associated with a pending enterprise user,
are removed after 90 days.
"""

import logging
from datetime import timedelta

from django.core.management.base import BaseCommand

from enterprise.models import EnterpriseCustomer, EnterpriseGroupMembership, PendingEnterpriseCustomerUser
from enterprise.retirement import INVITE_MAX_AGE_DAYS, purge_unused_invites, redact_and_delete_group_memberships
from enterprise.toggles import RETIREMENT_RECEIVERS_V2
from enterprise.utils import localized_utcnow

log = logging.getLogger(__name__)


class Command(BaseCommand):
    """
    Management command for ensuring any pending group membership, ie memberships associated with a pending enterprise
    user, are removed after 90 days. Optionally supply a ``--enterprise_customer`` arg to only run this command on
    a singular customer.

    The expired memberships are always removed. Their pending invite is removed too, but only when it is also unused
    under ``enterprise.retirement.invites_to_purge`` (the same rules as ``purge_unaccepted_pending_invites``): an
    invite re-sent, or given a new enrollment or membership, within 90 days is kept with its recent memberships.
    This is behind the ``enterprise.retirement_receivers_v2`` waffle flag; with the flag off, the previous behaviour
    is kept (each expired membership's invite is deleted, then the membership).

    Example usage:
        $ ./manage.py remove_expired_pending_group_memberships
    """
    help = 'Removes pending group memberships if they are older than 90 days.'

    def add_arguments(self, parser):
        parser.add_argument("-e", "--enterprise_customer")

    def handle(self, *args, **options):
        queryset = EnterpriseGroupMembership.all_objects.all()
        if enterprise_arg := options.get("enterprise_customer"):
            try:
                enterprise_customer = EnterpriseCustomer.objects.get(uuid=enterprise_arg)
                queryset = queryset.filter(group__enterprise_customer=enterprise_customer)
            except EnterpriseCustomer.DoesNotExist as exc:
                log.exception(f'Enterprise Customer: {enterprise_arg} not found')
                raise exc
        cutoff = localized_utcnow() - timedelta(days=INVITE_MAX_AGE_DAYS)
        expired_memberships = queryset.filter(
            enterprise_customer_user=None,
            pending_enterprise_customer_user__isnull=False,
            created__lte=cutoff,
        )
        if not RETIREMENT_RECEIVERS_V2.is_enabled():
            _remove_expired_memberships_and_their_invites(expired_memberships)
            return
        # A membership restored by adding the learner back to the group keeps its old ``created``, so it is only
        # expired when it was not modified within the window either.
        expired_memberships = expired_memberships.filter(modified__lte=cutoff)
        invite_ids = set(expired_memberships.values_list('pending_enterprise_customer_user_id', flat=True))
        memberships_deleted, admin_log_redacted = redact_and_delete_group_memberships(expired_memberships)
        # Removes only the invites still unused, checked with them locked, and blanks each before deleting it, with
        # its remaining pending memberships, if any.
        counts = purge_unused_invites(PendingEnterpriseCustomerUser, sorted(invite_ids), cutoff)
        log.info(
            '[Remove Expired Pending Group Memberships] Removed %d expired memberships (%d admin log entries '
            'redacted) and these unused invites: %s',
            memberships_deleted, admin_log_redacted, counts,
        )


def _remove_expired_memberships_and_their_invites(expired_memberships):
    """
    Previous behaviour, kept while ``enterprise.retirement_receivers_v2`` is off: delete each expired membership's
    pending invite, then hard-delete the membership.
    """
    for membership in expired_memberships:
        pecu_to_delete = membership.pending_enterprise_customer_user
        pecu_to_delete.delete()
        membership.refresh_from_db()
        # https://github.com/jazzband/django-model-utils/blob/master/model_utils/models.py#L133-L158
        membership.delete(soft=False)
