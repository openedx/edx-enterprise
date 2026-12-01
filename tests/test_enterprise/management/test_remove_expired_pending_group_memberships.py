"""
Tests for the django management command `remove_expired_pending_group_memberships`.
"""
from datetime import timedelta

from edx_toggles.toggles.testutils import override_waffle_flag
from pytest import mark

from django.core.management import call_command
from django.test import TestCase

from enterprise import models
from enterprise.toggles import RETIREMENT_RECEIVERS_V2
from enterprise.utils import localized_utcnow
from test_utils import factories


def _make_invite_old(membership):
    """
    Age the membership's pending invite past the 90-day window, so the shared purge rules treat it as unused.
    """
    old = localized_utcnow() - timedelta(days=91)
    models.PendingEnterpriseCustomerUser.objects.filter(pk=membership.pending_enterprise_customer_user_id).update(
        created=old, modified=old,
    )


def _make_membership_old(membership):
    """
    Age the membership past the 90-day window: created and last modified 91 days ago.
    """
    old = localized_utcnow() - timedelta(days=91)
    models.EnterpriseGroupMembership.all_objects.filter(pk=membership.pk).update(created=old, modified=old)


@override_waffle_flag(RETIREMENT_RECEIVERS_V2, active=True)
@mark.django_db
class RemoveExpiredPendingGroupMembershipsCommandTests(TestCase):
    """
    Test command `remove_expired_pending_group_memberships`.
    """
    command = 'remove_expired_pending_group_memberships'

    def test_specifying_a_customer_limits_command_scope(self):
        """
        Test that if the command is passed an optional ``--enterprise_customer`` arg, it will limit the scope of
        queryable objects to just that customer's memberships
        """
        # Target membership that should be removed because it has a pending user and is over 90 days old
        group_to_remove_from = factories.EnterpriseGroupFactory()
        membership_to_remove = factories.EnterpriseGroupMembershipFactory(
            group=group_to_remove_from,
            enterprise_customer_user=None,
        )
        _make_membership_old(membership_to_remove)
        _make_invite_old(membership_to_remove)

        # A membership that is older than 90 days but connected to a different customer
        membership_to_keep = factories.EnterpriseGroupMembershipFactory(
            enterprise_customer_user=None,
        )
        _make_membership_old(membership_to_keep)
        _make_invite_old(membership_to_keep)

        call_command(self.command, enterprise_customer=str(group_to_remove_from.enterprise_customer.uuid))

        assert not models.EnterpriseGroupMembership.all_objects.filter(pk=membership_to_remove.pk)
        assert not models.PendingEnterpriseCustomerUser.objects.filter(
            pk=membership_to_remove.pending_enterprise_customer_user.pk
        )

        assert models.EnterpriseGroupMembership.all_objects.filter(pk=membership_to_keep.pk)
        assert models.PendingEnterpriseCustomerUser.objects.filter(
            pk=membership_to_keep.pending_enterprise_customer_user.pk
        )

        # Sanity check
        call_command(self.command)
        assert not models.EnterpriseGroupMembership.all_objects.filter(pk=membership_to_keep.pk)
        assert not models.PendingEnterpriseCustomerUser.objects.filter(
            pk=membership_to_keep.pending_enterprise_customer_user.pk
        )

    def test_removing_old_records(self):
        """
        Test that the command properly hard deletes membership records and pending enterprise customer user records
        """
        # Target membership that should be removed because it has a pending user and is over 90 days old
        membership_to_remove = factories.EnterpriseGroupMembershipFactory(
            enterprise_customer_user=None,
        )
        _make_membership_old(membership_to_remove)
        _make_invite_old(membership_to_remove)

        # A membership that is older than 90 days but has a realized enterprise customer user
        old_membership_to_keep = factories.EnterpriseGroupMembershipFactory(
            pending_enterprise_customer_user=None,
        )
        old_membership_to_keep.created = localized_utcnow() - timedelta(days=91)
        old_membership_to_keep.save()

        # A membership that has a pending user but has not reached the 90 days cutoff
        new_pending_membership = factories.EnterpriseGroupMembershipFactory(
            enterprise_customer_user=None,
        )
        new_pending_membership.created = localized_utcnow()

        # Sanity check, a membership that is younger than 90 days and has a realized enterprise customer user
        membership = factories.EnterpriseGroupMembershipFactory(
            pending_enterprise_customer_user=None,
        )
        membership.created = localized_utcnow()
        membership.save()

        call_command(self.command)

        # Assert that pending memberships and pending customers are removed
        assert not models.EnterpriseGroupMembership.all_objects.filter(pk=membership_to_remove.pk)
        assert not models.PendingEnterpriseCustomerUser.objects.filter(
            pk=membership_to_remove.pending_enterprise_customer_user.pk
        )

        # Assert that expected memberships and users are kept
        assert models.EnterpriseGroupMembership.all_objects.filter(pk=old_membership_to_keep.pk)
        assert models.EnterpriseCustomerUser.objects.filter(pk=old_membership_to_keep.enterprise_customer_user.pk)

        assert models.EnterpriseGroupMembership.all_objects.filter(pk=new_pending_membership.pk)
        assert models.PendingEnterpriseCustomerUser.objects.filter(
            pk=new_pending_membership.pending_enterprise_customer_user.pk
        )

        assert models.EnterpriseGroupMembership.all_objects.filter(pk=membership.pk)
        assert models.EnterpriseCustomerUser.objects.filter(pk=membership.enterprise_customer_user.pk)

    def test_unused_invite_is_blanked_and_deleted(self):
        """
        An unused invite is blanked before it is deleted, so no history row keeps its email.
        """
        expired = factories.EnterpriseGroupMembershipFactory(enterprise_customer_user=None)
        _make_membership_old(expired)
        _make_invite_old(expired)
        invite_id = expired.pending_enterprise_customer_user_id

        call_command(self.command)

        assert not models.EnterpriseGroupMembership.all_objects.filter(pk=expired.pk).exists()
        assert not models.PendingEnterpriseCustomerUser.objects.filter(pk=invite_id).exists()
        assert not models.PendingEnterpriseCustomerUser.history.filter(id=invite_id).exists()

    def test_invite_with_a_recent_membership_keeps_it(self):
        """
        Only the expired membership goes; an invite with a recent membership in another group is still in use.
        """
        expired = factories.EnterpriseGroupMembershipFactory(enterprise_customer_user=None)
        _make_membership_old(expired)
        _make_invite_old(expired)
        invite = expired.pending_enterprise_customer_user
        recent = factories.EnterpriseGroupMembershipFactory(
            group=factories.EnterpriseGroupFactory(enterprise_customer=invite.enterprise_customer),
            enterprise_customer_user=None,
            pending_enterprise_customer_user=invite,
        )

        call_command(self.command)

        assert not models.EnterpriseGroupMembership.all_objects.filter(pk=expired.pk).exists()
        assert models.EnterpriseGroupMembership.all_objects.filter(pk=recent.pk).exists()
        assert models.PendingEnterpriseCustomerUser.objects.filter(pk=invite.pk).exists()

    def test_recently_re_sent_invite_is_kept_with_its_pending_enrollment(self):
        """
        An invite re-sent within the window (only ``modified`` changes) is kept, with its queued enrollment.
        """
        expired = factories.EnterpriseGroupMembershipFactory(enterprise_customer_user=None)
        _make_membership_old(expired)
        invite = expired.pending_enterprise_customer_user
        models.PendingEnterpriseCustomerUser.objects.filter(pk=invite.pk).update(
            created=localized_utcnow() - timedelta(days=200),
        )
        enrollment = factories.PendingEnrollmentFactory(user=invite)
        models.PendingEnrollment.objects.filter(pk=enrollment.pk).update(
            created=localized_utcnow() - timedelta(days=200),
        )

        call_command(self.command)

        assert not models.EnterpriseGroupMembership.all_objects.filter(pk=expired.pk).exists()
        assert models.PendingEnterpriseCustomerUser.objects.filter(pk=invite.pk).exists()
        assert models.PendingEnrollment.objects.filter(pk=enrollment.pk).exists()

    def test_expired_membership_already_removed_by_an_admin_is_deleted(self):
        """
        A soft-deleted (admin-removed) expired membership is hard-deleted too, with its unused invite.
        """
        expired = factories.EnterpriseGroupMembershipFactory(enterprise_customer_user=None)
        expired.delete()  # soft delete, as an admin removal does
        _make_membership_old(expired)
        _make_invite_old(expired)
        invite_id = expired.pending_enterprise_customer_user_id

        call_command(self.command)

        assert not models.EnterpriseGroupMembership.all_objects.filter(pk=expired.pk).exists()
        assert not models.PendingEnterpriseCustomerUser.objects.filter(pk=invite_id).exists()


@override_waffle_flag(RETIREMENT_RECEIVERS_V2, active=False)
@mark.django_db
class RemoveExpiredPendingGroupMembershipsFlagOffTests(TestCase):
    """
    With ``enterprise.retirement_receivers_v2`` off, the command keeps its previous behaviour.
    """
    command = 'remove_expired_pending_group_memberships'

    def test_deletes_the_invite_of_an_expired_membership_even_if_re_sent_recently(self):
        membership = factories.EnterpriseGroupMembershipFactory(enterprise_customer_user=None)
        _make_membership_old(membership)
        invite = membership.pending_enterprise_customer_user  # created now, so "re-sent recently"
        recent_membership = factories.EnterpriseGroupMembershipFactory(
            enterprise_customer_user=None, pending_enterprise_customer_user=invite,
        )

        call_command(self.command)

        assert not models.EnterpriseGroupMembership.all_objects.filter(pk=membership.pk).exists()
        assert not models.PendingEnterpriseCustomerUser.objects.filter(pk=invite.pk).exists()
        # Previous behaviour: the invite's other membership is left with no member.
        recent_membership = models.EnterpriseGroupMembership.all_objects.get(pk=recent_membership.pk)
        assert recent_membership.pending_enterprise_customer_user is None
        # Previous behaviour: the invite's history still holds the email.
        assert models.PendingEnterpriseCustomerUser.history.filter(
            id=invite.id, user_email=invite.user_email,
        ).exists()
