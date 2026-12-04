"""
Tests for the django management command `purge_unaccepted_pending_invites`.
"""
from datetime import timedelta
from unittest import mock

import ddt
from pytest import mark
from testfixtures import LogCapture

from django.core.management import CommandError, call_command
from django.test import TestCase

from enterprise.models import (
    EnterpriseGroupMembership,
    PendingEnrollment,
    PendingEnterpriseCustomerAdminUser,
    PendingEnterpriseCustomerUser,
)
from enterprise.utils import localized_utcnow
from test_utils import factories

COMMAND = 'purge_unaccepted_pending_invites'
LOGGER = 'enterprise.management.commands.purge_unaccepted_pending_invites'


def _days_ago(days):
    return localized_utcnow() - timedelta(days=days)


def _age(model, days, **filters):
    """
    Set ``created`` and ``modified`` of the matching rows to ``days`` ago, without running save receivers.
    """
    manager = getattr(model, 'all_objects', model.objects)
    manager.filter(**filters).update(created=_days_ago(days), modified=_days_ago(days))


@ddt.ddt
@mark.django_db
class PurgeUnacceptedPendingInvitesCommandTests(TestCase):
    """
    Tests for the `purge_unaccepted_pending_invites` command.
    """

    def setUp(self):
        super().setUp()
        self.old_learner_invite = factories.PendingEnterpriseCustomerUserFactory(user_email='old@example.com')
        self.old_admin_invite = factories.PendingEnterpriseCustomerAdminUserFactory(user_email='old.admin@example.com')
        self.new_learner_invite = factories.PendingEnterpriseCustomerUserFactory(user_email='new@example.com')
        _age(PendingEnterpriseCustomerUser, 91, pk=self.old_learner_invite.pk)
        _age(PendingEnterpriseCustomerAdminUser, 91, pk=self.old_admin_invite.pk)
        # The learner invite created alongside the admin invite is as old as the admin invite.
        _age(PendingEnterpriseCustomerUser, 91, user_email='old.admin@example.com')

    def _emails(self):
        return set(PendingEnterpriseCustomerUser.objects.values_list('user_email', flat=True))

    def test_dry_run_by_default(self):
        with LogCapture(LOGGER) as logs:
            call_command(COMMAND)

        assert PendingEnterpriseCustomerUser.objects.count() == 3
        assert PendingEnterpriseCustomerAdminUser.objects.count() == 1
        logs.check(
            (LOGGER, 'INFO',
             '[Purge Pending Invites] Dry run: would remove 1 pending enterprise customer admin users.'),
            (LOGGER, 'INFO', '[Purge Pending Invites] Dry run: would remove 2 pending enterprise customer users.'),
        )

    def test_commit_removes_only_old_invites_and_their_history(self):
        # A reminder updates an admin invite's modified; it is still removed, since only created counts for it.
        PendingEnterpriseCustomerAdminUser.objects.filter(pk=self.old_admin_invite.pk).update(
            modified=localized_utcnow(),
        )

        call_command(COMMAND, '--commit', '--sleep', '0')

        assert self._emails() == {'new@example.com'}
        assert not PendingEnterpriseCustomerAdminUser.objects.exists()
        assert not PendingEnterpriseCustomerUser.history.filter(user_email__startswith='old').exists()
        assert not PendingEnterpriseCustomerAdminUser.history.filter(user_email__startswith='old').exists()
        assert PendingEnterpriseCustomerUser.history.filter(id=self.new_learner_invite.id).exists()

    def test_commit_removes_pending_group_memberships_of_purged_invites(self):
        old_membership = factories.EnterpriseGroupMembershipFactory(
            enterprise_customer_user=None, pending_enterprise_customer_user=self.old_learner_invite,
        )
        _age(EnterpriseGroupMembership, 91, uuid=old_membership.uuid)
        new_membership = factories.EnterpriseGroupMembershipFactory(
            enterprise_customer_user=None, pending_enterprise_customer_user=self.new_learner_invite,
        )

        call_command(COMMAND, '--commit', '--sleep', '0')

        assert not EnterpriseGroupMembership.all_objects.filter(uuid=old_membership.uuid).exists()
        assert EnterpriseGroupMembership.all_objects.filter(uuid=new_membership.uuid).exists()

    def test_keeps_learner_invite_re_sent_recently(self):
        """
        Re-sending an invite (``update_or_create``) only updates ``modified``.
        """
        PendingEnterpriseCustomerUser.objects.filter(pk=self.old_learner_invite.pk).update(modified=_days_ago(1))

        call_command(COMMAND, '--commit', '--sleep', '0')

        assert 'old@example.com' in self._emails()

    def test_keeps_learner_invite_with_a_recent_pending_enrollment(self):
        enrollment = factories.PendingEnrollmentFactory(user=self.old_learner_invite)

        call_command(COMMAND, '--commit', '--sleep', '0')

        assert 'old@example.com' in self._emails()
        assert PendingEnrollment.objects.filter(pk=enrollment.pk).exists()

    def test_keeps_learner_invite_re_enrolled_in_the_same_course(self):
        """
        Enrolling the learner again in the same course updates the existing pending enrollment, not the invite.
        """
        customer = self.old_learner_invite.enterprise_customer
        course_id = 'course-v1:edX+DemoX+Demo_Course'
        customer.enroll_user_pending_registration_with_status('old@example.com', 'audit', course_id)
        _age(PendingEnrollment, 91, user=self.old_learner_invite)
        _age(PendingEnterpriseCustomerUser, 91, pk=self.old_learner_invite.pk)

        __, new_enrollments = customer.enroll_user_pending_registration_with_status(
            'old@example.com', 'audit', course_id,
        )

        assert new_enrollments == {course_id: False}  # the existing enrollment was updated, not a new one created
        call_command(COMMAND, '--commit', '--sleep', '0')
        assert 'old@example.com' in self._emails()
        assert PendingEnrollment.objects.filter(user=self.old_learner_invite, course_id=course_id).exists()

    def test_keeps_learner_invite_with_a_recent_group_membership(self):
        membership = factories.EnterpriseGroupMembershipFactory(
            enterprise_customer_user=None, pending_enterprise_customer_user=self.old_learner_invite,
        )

        call_command(COMMAND, '--commit', '--sleep', '0')

        assert 'old@example.com' in self._emails()
        assert EnterpriseGroupMembership.all_objects.filter(uuid=membership.uuid).exists()

    def test_keeps_old_learner_invite_whose_admin_invite_is_recent(self):
        """
        Registering through the learner invite is what activates the admin invite, so the pair must stay together.
        """
        admin_invite = factories.PendingEnterpriseCustomerAdminUserFactory(
            enterprise_customer=self.old_learner_invite.enterprise_customer, user_email='old@example.com',
        )

        call_command(COMMAND, '--commit', '--sleep', '0')

        assert 'old@example.com' in self._emails()
        assert PendingEnterpriseCustomerAdminUser.objects.filter(pk=admin_invite.pk).exists()

    def test_removes_old_admin_invite_but_keeps_its_recently_re_sent_learner_invite(self):
        PendingEnterpriseCustomerUser.objects.filter(user_email='old.admin@example.com').update(modified=_days_ago(1))

        call_command(COMMAND, '--commit', '--sleep', '0')

        assert not PendingEnterpriseCustomerAdminUser.objects.filter(pk=self.old_admin_invite.pk).exists()
        assert 'old.admin@example.com' in self._emails()

    @mock.patch('enterprise.management.commands.purge_unaccepted_pending_invites.time.sleep')
    def test_sleeps_between_batches(self, mock_sleep):
        call_command(COMMAND, '--commit', '--batch-size', '1', '--sleep', '2')

        assert self._emails() == {'new@example.com'}
        mock_sleep.assert_called_once_with(2.0)  # two learner invites in batches of one, no admin batch gap

    def test_rejects_invalid_batch_size(self):
        with self.assertRaisesMessage(CommandError, '--batch-size must be at least 1.'):
            call_command(COMMAND, '--batch-size', '0')

        assert PendingEnterpriseCustomerUser.objects.count() == 3

    @ddt.data(
        '-1',   # negative: time.sleep() would raise after the first batch was committed
        'nan',  # not a number
        'inf',  # would never wake up
    )
    def test_rejects_invalid_sleep_before_removing_anything(self, sleep):
        with self.assertRaisesMessage(CommandError, '--sleep must be a finite number of seconds, 0 or more.'):
            call_command(COMMAND, '--commit', '--batch-size', '1', '--sleep', sleep)

        assert PendingEnterpriseCustomerUser.objects.count() == 3
        assert PendingEnterpriseCustomerAdminUser.objects.count() == 1

    def _re_send(self, invite):
        PendingEnterpriseCustomerUser.objects.filter(pk=invite.pk).update(modified=localized_utcnow())

    def _add_pending_enrollment(self, invite):
        factories.PendingEnrollmentFactory(user=invite)

    def _add_group_membership(self, invite):
        factories.EnterpriseGroupMembershipFactory(
            enterprise_customer_user=None, pending_enterprise_customer_user=invite,
        )

    def _invite_as_admin(self, invite):
        factories.PendingEnterpriseCustomerAdminUserFactory(
            enterprise_customer=invite.enterprise_customer, user_email=invite.user_email,
        )

    @ddt.data(
        '_re_send',                 # re-sent: only modified changes
        '_add_pending_enrollment',  # enrolled in a course
        '_add_group_membership',    # added to a group
        '_invite_as_admin',         # invited as an admin, so the learner invite is kept with it
    )
    def test_keeps_invite_used_after_it_was_selected(self, activity):
        """
        Invites are selected first and removed in later batches. One used in between must be kept.
        """
        # Learner invites are removed in id order: old@ first, then old.admin@ after a sleep.
        late_invite = PendingEnterpriseCustomerUser.objects.get(user_email='old.admin@example.com')
        assert late_invite.id > self.old_learner_invite.id

        with mock.patch(
            'enterprise.management.commands.purge_unaccepted_pending_invites.time.sleep',
            side_effect=lambda seconds: getattr(self, activity)(late_invite),
        ), LogCapture(LOGGER) as logs:
            call_command(COMMAND, '--commit', '--batch-size', '1', '--sleep', '0')

        assert self._emails() == {'old.admin@example.com', 'new@example.com'}
        assert "'no_longer_eligible': 1" in logs.records[-1].getMessage()

    def test_has_no_days_option(self):
        """
        The window is fixed at 90 days, so a typo cannot purge recent invites.
        """
        with self.assertRaises(CommandError):
            call_command(COMMAND, '--days', '1', '--commit')

        assert PendingEnterpriseCustomerUser.objects.count() == 3
