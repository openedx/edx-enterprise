"""
Helpers that remove a learner's pending enterprise invites when the learner is retired.

Pending invites (``PendingEnterpriseCustomerUser`` and ``PendingEnterpriseCustomerAdminUser``) only hold an
email address, so they can only be matched on the learner's original email.

Every invite is removed in this order, so no copy of the email survives anywhere:

1. Overwrite ``user_email`` with a per-row placeholder. The data warehouse replicates deletes as soft deletes
   and keeps a row's last values, so the row is blanked before it is deleted. The placeholder is never the
   LMS retired email: ``handle_user_post_save`` links pending invites to any user whose email matches, so
   writing the retired email would link the invite to the retired account.
2. Delete the invite's pending group memberships, as ``remove_expired_pending_group_memberships`` does, after
   redacting their Django admin log entries (a membership's ``__str__`` includes its invite's, so the email).
   Deleting the invite alone would leave memberships with no member, which the group learners API cannot serialize.
3. Delete the invite.
4. Blank, then delete, every history row of the invite.
5. Redact the Django admin log entries for the invite. Their ``object_repr`` is the invite's ``__str__``, which
   includes the email. The entries are kept, without the email, as the record of the staff action.

The live row is blanked with ``QuerySet.update()`` so that no ``post_save`` receiver runs (saving a pending
admin invite creates a pending learner invite). Its history is removed in step 4 anyway.

History rows holding the email that belong to other invites (deleted earlier, or since changed to another email in
the admin) are blanked and deleted too. Only the rows holding the email are removed, so the history of an invite that
now belongs to someone else is kept. For such an invite, only the admin log entries that show the email are redacted.
"""
import logging

from django.contrib.admin.models import LogEntry
from django.contrib.contenttypes.models import ContentType
from django.db import transaction
from django.db.models import Exists, OuterRef

from enterprise.models import (
    EnterpriseFeatureUserRoleAssignment,
    EnterpriseGroupMembership,
    PendingEnterpriseCustomerAdminUser,
    PendingEnterpriseCustomerUser,
    SystemWideEnterpriseUserRoleAssignment,
)

try:
    from openedx.core.djangoapps.user_api.models import UserRetirementRequest
except ImportError:
    UserRetirementRequest = None

logger = logging.getLogger(__name__)

PENDING_INVITE_MODELS = (PendingEnterpriseCustomerAdminUser, PendingEnterpriseCustomerUser)

# Privacy Q9 (tech spec F1.10): pending invites nobody accepts are kept for at most 90 days.
INVITE_MAX_AGE_DAYS = 90


def invites_to_purge(cutoff):
    """
    Return ``(admin_invites, learner_invites)`` querysets of the invites not accepted, nor used, since ``cutoff``.

    An accepted invite is deleted when the person registers, so an invite still present was never accepted.
    Both 90-day jobs (``purge_unaccepted_pending_invites`` and ``remove_expired_pending_group_memberships``) use
    these rules, so they agree on when an invite is unused.

    * Admin invites: created before ``cutoff``. Their ``modified`` moves when a reminder is sent, which is not a
      new invite.
    * Learner invites: created and last modified before ``cutoff``, with no pending enrollment or group membership
      added or changed since (for example re-enrolled in the same course, or added back to a group). license-manager
      and enterprise-access re-send an existing invite through ``pending-enterprise-learner/``, which only updates
      ``modified``; enrollments and memberships can be added to an existing invite. A learner invite whose admin
      invite is kept is kept too, because registering through it is what creates the ``EnterpriseCustomerUser`` that
      activates the admin invite.

    Both querysets depend only on ``cutoff``, so a dry run reports what a real run removes.
    """
    admin_invites = PendingEnterpriseCustomerAdminUser.objects.filter(created__lt=cutoff)
    kept_admin_invite = PendingEnterpriseCustomerAdminUser.objects.filter(
        enterprise_customer_id=OuterRef('enterprise_customer_id'),
        user_email=OuterRef('user_email'),
        created__gte=cutoff,
    )
    learner_invites = PendingEnterpriseCustomerUser.objects.filter(
        created__lt=cutoff,
        modified__lt=cutoff,
    ).exclude(
        # ``modified``, not ``created``: enrolling the learner again in the same course updates the existing pending
        # enrollment (``enroll_user_pending_registration_with_status``), and adding them back to a group restores
        # the old membership (``assign_learners``). ``modified`` is never earlier than ``created``, so this can only
        # keep more invites.
        pendingenrollment__modified__gte=cutoff,
    ).exclude(
        # Deliberately includes memberships an admin has since removed (soft-deleted): a recent membership is a
        # recent use of the invite, and counting it can only keep an invite longer, never delete it too early.
        memberships__modified__gte=cutoff,
    ).exclude(
        Exists(kept_admin_invite),
    )
    return admin_invites, learner_invites


def _empty_counts():
    return {'invites': 0, 'group_memberships': 0, 'history_rows': 0, 'admin_log_entries': 0}


def redacted_invite_email(invite_id):
    """
    Return the placeholder email written to an invite and its history before they are deleted.
    """
    return f'retired-invite-{invite_id}@retired.invalid'


def redacted_admin_log_repr(model, object_id):
    """
    Return the text that replaces the email-bearing ``object_repr`` of an object's admin log entries.
    """
    return f'<{model._meta.object_name} {object_id}>: redacted on retirement'


def _redact_and_delete_history(model, invite_id, history_ids=None):
    """
    Blank and delete history rows of one invite: all of them, or only ``history_ids``. Returns the rows deleted.
    """
    rows = model.history.model.objects.filter(id=invite_id)
    if history_ids is not None:
        rows = rows.filter(history_id__in=history_ids)
    rows.update(user_email=redacted_invite_email(invite_id))
    return rows.delete()[0]


def _redact_admin_log(model, object_id, email=None):
    """
    Replace ``object_repr`` on the admin log entries of one object, or only on those that show ``email``.

    Returns the number of entries changed.
    """
    replacement = redacted_admin_log_repr(model, object_id)
    entries = LogEntry.objects.filter(content_type=ContentType.objects.get_for_model(model), object_id=str(object_id))
    if email is not None:
        entries = entries.filter(object_repr__icontains=email)
    return entries.exclude(object_repr=replacement).update(object_repr=replacement)


def redact_and_delete_group_memberships(memberships):
    """
    Redact the admin log entries of the given group memberships, then hard-delete them.

    Returns a ``(memberships_deleted, admin_log_entries_redacted)`` tuple.
    """
    deleted = redacted = 0
    for membership in memberships:
        redacted += _redact_admin_log(EnterpriseGroupMembership, membership.uuid)
        membership.delete(soft=False)
        deleted += 1
    return deleted, redacted


def _delete_pending_group_memberships(model, invite_id):
    """
    Redact the admin log entries of a pending learner invite's group memberships, then hard-delete them.

    Returns a ``(memberships_deleted, admin_log_entries_redacted)`` tuple.
    """
    if model is not PendingEnterpriseCustomerUser:
        return 0, 0
    return redact_and_delete_group_memberships(
        EnterpriseGroupMembership.all_objects.filter(pending_enterprise_customer_user_id=invite_id)
    )


def redact_and_delete_invites(model, invite_ids):
    """
    Remove the given live invites of ``model``, following the order in the module docstring.

    Arguments:
        model: ``PendingEnterpriseCustomerUser`` or ``PendingEnterpriseCustomerAdminUser``.
        invite_ids: ids of the invites. Ids that no longer exist are skipped.

    Returns:
        A dict with the number of invites, group memberships and history rows deleted, and of admin log entries
        redacted. It holds no personal data, so it can be logged.
    """
    counts = _empty_counts()
    with transaction.atomic():
        for invite_id in invite_ids:
            invite = model.objects.filter(id=invite_id)
            if not invite.update(user_email=redacted_invite_email(invite_id)):
                continue
            memberships_deleted, membership_log_redacted = _delete_pending_group_memberships(model, invite_id)
            counts['group_memberships'] += memberships_deleted
            counts['admin_log_entries'] += membership_log_redacted
            counts['invites'] += invite.delete()[1].get(model._meta.label, 0)
            counts['history_rows'] += _redact_and_delete_history(model, invite_id)
            counts['admin_log_entries'] += _redact_admin_log(model, invite_id)
    return counts


def purge_unused_invites(model, invite_ids, cutoff):
    """
    Remove those of the given invites of ``model`` that are still unused under ``invites_to_purge(cutoff)``.

    Used by the 90-day purge commands, which select the ids first and remove them later, in batches. An invite can be
    re-sent, or given a new enrollment or membership, in between, so eligibility is checked again here, in the same
    transaction as the delete, with the invites locked (``SELECT ... FOR UPDATE``). A re-send that commits first is
    seen by this check and the invite is kept; one that comes after waits for the delete and then creates a new
    invite. Account retirement does not use this: it removes a learner's invites unconditionally.

    Accepted risk: saving an admin invite runs ``create_pending_enterprise_admin_user``, whose plain
    ``get_or_create`` does not wait for this lock. If a new admin invite is saved for the same email while this batch
    is deleting the learner invite, it can find the learner invite just before it is deleted and leave the admin
    invite without one. The window is one batch transaction, and it repairs itself: that receiver runs on every save
    of the admin invite (including the reminder task's), so the next save creates the learner invite again.

    Returns:
        A counts dict like ``redact_and_delete_invites``, plus ``no_longer_eligible``: the ids skipped because they
        were used, or already removed, since they were selected.
    """
    eligible = dict(zip(PENDING_INVITE_MODELS, invites_to_purge(cutoff)))[model]
    with transaction.atomic():
        still_eligible = list(
            eligible.filter(id__in=invite_ids).select_for_update().order_by('id').values_list('id', flat=True)
        )
        counts = redact_and_delete_invites(model, still_eligible)
    counts['no_longer_eligible'] = len(set(invite_ids)) - len(still_eligible)
    return counts


def _remove_email_from_other_invites_history(model, email):
    """
    Blank and delete the history rows still holding ``email``, which belong to other invites (the learner's own
    invites and their history are already removed).

    All admin log entries of an invite that no longer exists are redacted. An invite that still exists now
    belongs to another email, so only its entries that show ``email`` are. Returns a counts dict like
    ``redact_and_delete_invites``.
    """
    counts = _empty_counts()
    rows = model.history.model.objects.filter(user_email__iexact=email)
    history_ids_by_invite = {}
    for invite_id, history_id in rows.values_list('id', 'history_id'):
        history_ids_by_invite.setdefault(invite_id, []).append(history_id)
    with transaction.atomic():
        for invite_id, history_ids in history_ids_by_invite.items():
            counts['history_rows'] += _redact_and_delete_history(model, invite_id, history_ids)
            invite_exists = model.objects.filter(id=invite_id).exists()
            counts['admin_log_entries'] += _redact_admin_log(model, invite_id, email if invite_exists else None)
    return counts


def retire_pending_invites_for_email(original_email):
    """
    Remove every pending learner and admin invite for ``original_email`` with its group memberships and
    history, redact their admin log entries, and remove ``original_email`` from the history of other invites.

    Matching is case-insensitive. Safe to call more than once: a second call finds nothing.

    Returns:
        A dict of counts. It holds no personal data, so it can be logged.
    """
    totals = {'group_memberships': 0, 'history_rows': 0, 'admin_log_entries': 0}
    for model in PENDING_INVITE_MODELS:
        invite_ids = list(model.objects.filter(user_email__iexact=original_email).values_list('id', flat=True))
        counts = redact_and_delete_invites(model, invite_ids)
        history_counts = _remove_email_from_other_invites_history(model, original_email)
        totals[model._meta.model_name] = counts['invites']
        for key in ('group_memberships', 'history_rows', 'admin_log_entries'):
            totals[key] += counts[key] + history_counts[key]
    return totals


def is_user_retired(user_id):
    """
    Return whether the user asked to be retired (a ``UserRetirementRequest`` exists), or ``False`` outside the LMS.

    The LMS keeps a retired learner's ``auth_user`` row and enterprise links, so code that grants them something again
    must check this. Requests are kept after the retirement completes and include learners in the cooling-off period.
    """
    if UserRetirementRequest is None:
        return False
    return UserRetirementRequest.objects.filter(user_id=user_id).exists()


def retire_roles_and_group_memberships(user_id):
    """
    Delete a retiring learner's enterprise role assignments and group memberships (ENT-12476, tech spec F1.11).

    * ``SystemWideEnterpriseUserRoleAssignment`` rows and all their history. Deleting a row writes a final history
      row, so the history is deleted afterwards.
    * ``EnterpriseFeatureUserRoleAssignment`` rows (no history).
    * The ``EnterpriseGroupMembership`` rows of the learner's ``EnterpriseCustomerUser`` links, including removed
      (soft-deleted) ones, hard-deleted after their Django admin log entries are redacted, and then their history.

    The ``EnterpriseCustomerUser`` links themselves are not deleted here (ENT-12545). Safe to call more than once.

    Returns:
        A dict of the number of rows deleted, and admin log entries redacted. It holds no personal data.
    """
    with transaction.atomic():
        system_wide_deleted = SystemWideEnterpriseUserRoleAssignment.objects.filter(user_id=user_id).delete()[1].get(
            SystemWideEnterpriseUserRoleAssignment._meta.label, 0
        )
        system_wide_history_deleted = SystemWideEnterpriseUserRoleAssignment.history.model.objects.filter(
            user_id=user_id,
        ).delete()[0]
        feature_deleted = EnterpriseFeatureUserRoleAssignment.objects.filter(user_id=user_id).delete()[0]
        memberships = EnterpriseGroupMembership.all_objects.filter(enterprise_customer_user__user_id=user_id)
        membership_uuids = list(memberships.values_list('uuid', flat=True))
        memberships_deleted, admin_log_redacted = redact_and_delete_group_memberships(memberships)
        membership_history_deleted = EnterpriseGroupMembership.history.model.objects.filter(
            uuid__in=membership_uuids,
        ).delete()[0]
    return {
        'system_wide_role_assignments': system_wide_deleted,
        'system_wide_role_assignment_history': system_wide_history_deleted,
        'feature_role_assignments': feature_deleted,
        'group_memberships': memberships_deleted,
        'group_membership_history': membership_history_deleted,
        'admin_log_entries': admin_log_redacted,
    }
