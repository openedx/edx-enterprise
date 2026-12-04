"""
Management command that removes pending learner and admin invites that were never accepted within 90 days.
"""

import logging
import math
import time
from collections import Counter
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError

from enterprise.models import PendingEnterpriseCustomerAdminUser, PendingEnterpriseCustomerUser
from enterprise.retirement import INVITE_MAX_AGE_DAYS, invites_to_purge, purge_unused_invites
from enterprise.utils import batch, localized_utcnow

log = logging.getLogger(__name__)


class Command(BaseCommand):
    """
    Remove pending learner and admin invites not accepted within 90 days, with their history (Privacy Q9, F1.10).

    Which invites qualify is decided by ``enterprise.retirement.invites_to_purge``: recently re-sent or used learner
    invites, and learner invites whose admin invite is kept, are not removed. Each batch checks this again, with the
    invites locked, right before removing them, so an invite used while the command runs is kept. Each invite is
    blanked before it is deleted, together with its pending group memberships, see ``enterprise.retirement``.
    Removing a learner invite also removes its queued ``PendingEnrollment`` rows.

    Dry run by default: it only reports how many invites would be removed. Pass ``--commit`` to remove them.

    Example usage:
        $ ./manage.py lms purge_unaccepted_pending_invites
        $ ./manage.py lms purge_unaccepted_pending_invites --commit --batch-size 500 --sleep 1
    """
    help = f'Removes pending learner and admin invites not accepted within {INVITE_MAX_AGE_DAYS} days.'

    def add_arguments(self, parser):
        parser.add_argument('--commit', action='store_true', help='Remove the invites. Without it, dry run.')
        parser.add_argument('--batch-size', type=int, default=500, help='Invites removed per transaction.')
        parser.add_argument('--sleep', type=float, default=1.0, help='Seconds to wait between batches.')

    def handle(self, *args, **options):
        batch_size = options['batch_size']
        if batch_size < 1:
            raise CommandError('--batch-size must be at least 1.')
        sleep = options['sleep']
        if not math.isfinite(sleep) or sleep < 0:
            raise CommandError('--sleep must be a finite number of seconds, 0 or more.')

        cutoff = localized_utcnow() - timedelta(days=INVITE_MAX_AGE_DAYS)
        admin_invites, learner_invites = invites_to_purge(cutoff)
        for model, invites in ((PendingEnterpriseCustomerAdminUser, admin_invites),
                               (PendingEnterpriseCustomerUser, learner_invites)):
            invite_ids = list(invites.order_by('id').values_list('id', flat=True))
            if not options['commit']:
                log.info('[Purge Pending Invites] Dry run: would remove %d %s.',
                         len(invite_ids), model._meta.verbose_name_plural)
                continue

            totals = Counter()
            for index, invite_batch in enumerate(batch(invite_ids, batch_size=batch_size)):
                if index:
                    time.sleep(sleep)
                totals.update(purge_unused_invites(model, invite_batch, cutoff))
            log.info('[Purge Pending Invites] Removed %s: %s', model._meta.verbose_name_plural, dict(totals))
