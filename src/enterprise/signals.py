"""
Django signal handlers.
"""

from logging import getLogger
from typing import Any

from openedx_events.learning.signals import COURSE_ENROLLMENT_CHANGED, COURSE_UNENROLLMENT_COMPLETED
from slumber.exceptions import HttpClientError
from social_core.backends.saml import SAMLAuth

from django.conf import settings
from django.contrib.auth.models import AbstractUser, User  # pylint: disable=imported-auth-user
from django.db import transaction
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver
from django.http import HttpRequest

from consent.helpers import grant_implied_data_sharing_consent
from enterprise import models, roles_api
from enterprise.api import activate_admin_permissions
from enterprise.api_client.enterprise_catalog import EnterpriseCatalogApiClient
from enterprise.decorators import disable_for_loaddata
from enterprise.platform_support.api import enterprise_customer_for_request
from enterprise.platform_support.tasks import clear_enterprise_customer_data_consent_share_cache
from enterprise.platform_support.utils import clear_data_consent_share_cache, is_enterprise_learner
from enterprise.retirement import is_user_retired, retire_pending_invites_for_email, retire_roles_and_group_memberships
from enterprise.tasks import create_enterprise_enrollment
from enterprise.toggles import RETIREMENT_RECEIVERS_V2
from enterprise.utils import (
    NotConnectedToOpenEdX,
    get_default_catalog_content_filter,
    unset_enterprise_learner_language,
    unset_language_of_all_enterprise_learners,
)
from integrated_channels.blackboard.models import BlackboardEnterpriseCustomerConfiguration
from integrated_channels.canvas.models import CanvasEnterpriseCustomerConfiguration
from integrated_channels.cornerstone.models import CornerstoneEnterpriseCustomerConfiguration
from integrated_channels.degreed2.models import Degreed2EnterpriseCustomerConfiguration
from integrated_channels.degreed.models import DegreedEnterpriseCustomerConfiguration
from integrated_channels.integrated_channel.tasks import mark_orphaned_content_metadata_audit
from integrated_channels.moodle.models import MoodleEnterpriseCustomerConfiguration
from integrated_channels.sap_success_factors.models import SAPSuccessFactorsEnterpriseCustomerConfiguration

try:
    from common.djangoapps.third_party_auth.provider import Registry
except ImportError:
    Registry = None

try:
    from openedx.core.djangoapps.commerce.utils import ecommerce_api_client
except ImportError:
    ecommerce_api_client = None

# This is a temporary import path while we transition from integrated_channels to channel_integrations
if getattr(settings, 'ENABLE_LEGACY_INTEGRATED_CHANNELS', True):
    from integrated_channels.integrated_channel.tasks import (
        transmit_single_learner_data,
        transmit_single_subsection_learner_data,
    )
else:
    from channel_integrations.integrated_channel.tasks import (  # pylint: disable=import-error
        transmit_single_learner_data,
        transmit_single_subsection_learner_data,
    )

logger = getLogger(__name__)
_UNSAVED_FILEFIELD = 'unsaved_filefield'
INTEGRATED_CHANNELS = [
    BlackboardEnterpriseCustomerConfiguration,
    CanvasEnterpriseCustomerConfiguration,
    CornerstoneEnterpriseCustomerConfiguration,
    DegreedEnterpriseCustomerConfiguration,
    Degreed2EnterpriseCustomerConfiguration,
    MoodleEnterpriseCustomerConfiguration,
    SAPSuccessFactorsEnterpriseCustomerConfiguration,
]

# Default number of seconds to use as task countdown
# if not otherwise specified via Django settings.
DEFAULT_COUNTDOWN = 3


@disable_for_loaddata
def handle_user_post_save(sender, **kwargs):  # pylint: disable=unused-argument
    """
    Handle User model changes. Context: This signal runs any time a user logs in, including b2c users.

    Steps:

    1. Check for existing PendingEnterpriseCustomerUser(s) for user's email. If one
       or more exists, create an EnterpriseCustomerUser record for each which will
       ensure the user has the "enterprise_learner" role.

    2. When we get a new EnterpriseCustomerUser record (or an existing record if
       one existed), check if the PendingEnterpriseCustomerUser has any pending
       course enrollments. If so, enroll the user in these courses.

    3. Delete the PendingEnterpriseCustomerUser record as its no longer needed.

    4. Using the newly created EnterpriseCustomerUser (or an existing record if one
       existed), check if there is a PendingEnterpriseCustomerAdminUser. If so,
       create an EnterpriseCustomerAdmin record and ensure the user has the
       "enterprise_admin" role.
    """
    created = kwargs.get("created", False)
    user_instance = kwargs.get("instance", None)

    if user_instance is None:
        return  # should never happen, but better safe than 500 error

    pending_ecus = models.PendingEnterpriseCustomerUser.objects.filter(user_email=user_instance.email)

    # link PendingEnterpriseCustomerUser to the EnterpriseCustomer and fulfill pending enrollments
    for pending_ecu in pending_ecus:
        enterprise_customer_user = pending_ecu.link_pending_enterprise_user(
            user=user_instance,
            is_user_created=created,
        )
        pending_ecu.fulfill_pending_course_enrollments(enterprise_customer_user)
        pending_ecu.fulfill_pending_group_memberships(enterprise_customer_user)
        pending_ecu.delete()

    enterprise_customer_users = models.EnterpriseCustomerUser.objects.filter(user_id=user_instance.id)
    for enterprise_customer_user in enterprise_customer_users:
        # activate admin permissions for an existing EnterpriseCustomerUser(s), if applicable
        activate_admin_permissions(enterprise_customer_user)


@receiver(pre_save, sender=models.EnterpriseCustomer)
def update_lang_pref_of_all_learners(sender, instance, **kwargs):  # pylint: disable=unused-argument
    """
    Update the language preference of all the learners belonging to the enterprise customer.
    Set the language preference to the value enterprise customer has used as the `default_language`.
    """
    # Unset the language preference when a new learner is linked with the enterprise customer.
    # The middleware in the enterprise will handle the cases for setting a proper language for the learner.
    if instance.default_language:
        prev_state = models.EnterpriseCustomer.objects.filter(uuid=instance.uuid).first()
        if prev_state is None or prev_state.default_language != instance.default_language:
            # Unset the language preference of all the learners linked with the enterprise customer.
            # The middleware in the enterprise will handle the cases for setting a proper language for the learner.
            unset_language_of_all_enterprise_learners(instance)


@receiver(pre_save, sender=models.EnterpriseCustomerBrandingConfiguration)
def skip_saving_logo_file(sender, instance, **kwargs):     # pylint: disable=unused-argument
    """
    To avoid saving the logo image at an incorrect path, skip saving it.
    """
    if not instance.id and not hasattr(instance, _UNSAVED_FILEFIELD):
        setattr(instance, _UNSAVED_FILEFIELD, instance.logo)
        instance.logo = None


@receiver(post_save, sender=models.EnterpriseCustomerBrandingConfiguration)
def save_logo_file(sender, instance, **kwargs):            # pylint: disable=unused-argument
    """
    Now that the object is instantiated and instance.id exists, save the image at correct path and re-save the model.
    """
    if kwargs['created'] and hasattr(instance, _UNSAVED_FILEFIELD):
        instance.logo = getattr(instance, _UNSAVED_FILEFIELD)
        delattr(instance, _UNSAVED_FILEFIELD)
        instance.save()


@receiver(post_save, sender=models.EnterpriseCustomerCatalog, dispatch_uid='default_content_filter')
def default_content_filter(sender, instance, **kwargs):     # pylint: disable=unused-argument
    """
    Set default value for `EnterpriseCustomerCatalog.content_filter` if not already set.
    """
    if kwargs['created'] and not instance.content_filter:
        instance.content_filter = get_default_catalog_content_filter()
        instance.save()


@receiver(post_delete, sender=models.EnterpriseCustomerUser)
def delete_enterprise_admin_role_assignment(sender, instance, **kwargs):     # pylint: disable=unused-argument
    """
    Delete the associated enterprise admin role assignment record when deleting an EnterpriseCustomerUser record.
    """
    if instance.user:
        roles_api.delete_admin_role_assignment(
            user=instance.user,
            enterprise_customer=instance.enterprise_customer,
        )


@receiver(post_save, sender=models.EnterpriseCustomerUser)
def assign_or_delete_enterprise_learner_role(sender, instance, **kwargs):     # pylint: disable=unused-argument
    """
    Assign or delete enterprise_learner role for EnterpriseCustomerUser when created or updated.

    The enterprise_learner role is assigned when a new EnterpriseCustomerUser record is
    initially created and removed when a EnterpriseCustomerUser record is updated and
    unlinked (i.e., soft delete - see ENT-2538).
    """
    if not instance.user:
        return

    if (kwargs['created'] or instance.linked) and is_user_retired(instance.user_id) and (
        RETIREMENT_RECEIVERS_V2.is_enabled()
    ):
        # Retirement deletes the learner's role assignments but keeps this link; don't grant the role again. The flag
        # is only read for retired learners, so ordinary saves don't depend on (or cache) its value.
        return

    if kwargs['created']:
        roles_api.assign_learner_role(
            instance.user,
            enterprise_customer=instance.enterprise_customer,
        )
    elif not kwargs['created']:
        # EnterpriseCustomerUser record was updated
        if instance.linked:
            roles_api.assign_learner_role(
                instance.user,
                enterprise_customer=instance.enterprise_customer,
            )
        else:
            roles_api.delete_learner_role_assignment(
                user=instance.user,
                enterprise_customer=instance.enterprise_customer,
            )


@receiver(post_delete, sender=models.EnterpriseCustomerUser)
def delete_enterprise_learner_role_assignment(sender, instance, **kwargs):     # pylint: disable=unused-argument
    """
    Delete the associated enterprise learner role assignment record when deleting an EnterpriseCustomerUser record.
    """
    if not instance.user:
        return

    roles_api.delete_learner_role_assignment(
        user=instance.user,
        enterprise_customer=instance.enterprise_customer,
    )


@receiver(post_save, sender=models.EnterpriseCustomerUser)
def update_learner_language_preference(sender, instance, created, **kwargs):     # pylint: disable=unused-argument
    """
    Update the language preference of the learner.
    Set the language preference to the value enterprise customer has used as the `default_language`.
    """
    # Unset the language preference when a new learner is linked with the enterprise customer.
    # The middleware in the enterprise will handle the cases for setting a proper language for the learner.
    if created and instance.enterprise_customer.default_language:
        unset_enterprise_learner_language(instance)


@receiver(post_save, sender=models.EnterpriseCourseEnrollment)
@disable_for_loaddata
def grant_implied_data_sharing_consent_receiver(sender, instance, created, **kwargs):  # pylint: disable=unused-argument
    """
    Grant data sharing consent for new enrollments of customers with externally managed consent.

    These customers collect consent outside of edX, so learners are never prompted and no consent
    record would otherwise be written, which excludes their enrollments from learner progress reporting.
    """
    if not created:
        return

    enterprise_customer_user = instance.enterprise_customer_user
    enterprise_customer = enterprise_customer_user.enterprise_customer
    # Unlinked learners are excluded from learner progress reporting, and from the backfill command.
    if not enterprise_customer.implies_data_sharing_consent or not enterprise_customer_user.linked:
        return

    username = enterprise_customer_user.username
    if not username:
        return

    # Failing to record consent must not fail the enrollment; missed records can be backfilled
    # with the `backfill_implied_dsc_records` management command.
    try:
        consent_created = grant_implied_data_sharing_consent(
            username=username,
            course_id=instance.course_id,
            enterprise_customer=enterprise_customer,
        )
    except Exception:  # pylint: disable=broad-except
        logger.exception(
            '[Implied DSC] Failed to grant externally managed data sharing consent. '
            'EnterpriseCustomer: %s, Username: %s, CourseId: %s',
            enterprise_customer.uuid,
            username,
            instance.course_id,
        )
        return

    if consent_created:
        logger.info(
            '[Implied DSC] Granted externally managed data sharing consent. '
            'EnterpriseCustomer: %s, Username: %s, CourseId: %s',
            enterprise_customer.uuid,
            username,
            instance.course_id,
        )


@receiver(post_save, sender=models.PendingEnterpriseCustomerAdminUser)
def create_pending_enterprise_admin_user(sender, instance, **kwargs):  # pylint: disable=unused-argument
    """
    Creates a PendingEnterpriseCustomerUser when a PendingEnterpriseCustomerAdminUser is created.
    """
    models.PendingEnterpriseCustomerUser.objects.get_or_create(
        enterprise_customer=instance.enterprise_customer,
        user_email=instance.user_email,
    )


@receiver(post_delete, sender=models.PendingEnterpriseCustomerAdminUser)
def delete_pending_enterprise_admin_user(sender, instance, **kwargs):  # pylint: disable=unused-argument
    """
    Deletes a PendingEnterpriseCustomerUser when its associated PendingEnterpriseCustomerAdminUser is removed.
    """
    models.PendingEnterpriseCustomerUser.objects.filter(
        enterprise_customer=instance.enterprise_customer,
        user_email=instance.user_email,
    ).delete()


@receiver(post_save, sender=models.EnterpriseCatalogQuery)
def update_enterprise_catalog_query(sender, instance, **kwargs):     # pylint: disable=unused-argument
    """
    Sync data changes from Enterprise Catalog Query to the Enterprise Customer Catalog.
    """
    updated_content_filter = instance.content_filter
    logger.info(
        'Running update_enterprise_catalog_query for Catalog Query {} with updated_content_filter {}'.format(
            instance.pk,
            updated_content_filter
        )
    )
    catalogs = instance.enterprise_customer_catalogs.all()

    for catalog in catalogs:
        logger.info(
            'update_enterprise_catalog_query is updating catalog {} with the updated_content_filter.'.format(
                catalog.uuid
            )
        )
        catalog.content_filter = updated_content_filter
        catalog.save()  # This save will trigger the update_enterprise_catalog_data() receiver below


@receiver(post_save, sender=models.EnterpriseCustomerCatalog)
def update_enterprise_catalog_data(sender, instance, **kwargs):     # pylint: disable=unused-argument
    """
    Send data changes to Enterprise Catalogs to the Enterprise Catalog Service.

    Additionally sends a request to update the catalog's metadata from discovery, and index any relevant content for
    Algolia.
    """
    catalog_uuid = instance.uuid
    catalog_query_uuid = str(instance.enterprise_catalog_query.uuid) if instance.enterprise_catalog_query else None
    query_title = getattr(instance.enterprise_catalog_query, 'title', None)
    include_exec_ed_2u_courses = getattr(instance.enterprise_catalog_query, 'include_exec_ed_2u_courses', False)
    try:
        catalog_client = EnterpriseCatalogApiClient()
        if kwargs['created']:
            response = catalog_client.get_enterprise_catalog(
                catalog_uuid=catalog_uuid,
                # Suppress 404 exception on create since we do not expect the catalog
                # to exist yet in enterprise-catalog
                should_raise_exception=False,
            )
        else:
            response = catalog_client.get_enterprise_catalog(catalog_uuid=catalog_uuid)
    except NotConnectedToOpenEdX as exc:
        logger.exception(
            'Unable to update Enterprise Catalog {}'.format(str(catalog_uuid)), exc_info=exc
        )
    else:
        if not response:
            # catalog with matching uuid does NOT exist in enterprise-catalog
            # service, so we should create a new catalog
            catalog_client.create_enterprise_catalog(
                str(catalog_uuid),
                str(instance.enterprise_customer.uuid),
                instance.enterprise_customer.name,
                instance.title,
                instance.content_filter,
                instance.enabled_course_modes,
                instance.publish_audit_enrollment_urls,
                catalog_query_uuid,
                query_title,
                include_exec_ed_2u_courses,
            )
        else:
            # catalog with matching uuid does exist in enterprise-catalog
            # service, so we should update the existing catalog
            update_fields = {
                'enterprise_customer': str(instance.enterprise_customer.uuid),
                'enterprise_customer_name': instance.enterprise_customer.name,
                'title': instance.title,
                'content_filter': instance.content_filter,
                'enabled_course_modes': instance.enabled_course_modes,
                'publish_audit_enrollment_urls': instance.publish_audit_enrollment_urls,
                'catalog_query_uuid': catalog_query_uuid,
                'query_title': query_title,
                'include_exec_ed_2u_courses': include_exec_ed_2u_courses,
            }
            catalog_client.update_enterprise_catalog(catalog_uuid, **update_fields)
        # Refresh catalog on all creates and updates
        catalog_client.refresh_catalogs([instance])


@receiver(post_delete, sender=models.EnterpriseCustomerCatalog)
def delete_enterprise_catalog_data(sender, instance, **kwargs):     # pylint: disable=unused-argument
    """
    Send deletions of Enterprise Catalogs to the Enterprise Catalog Service.
    """
    catalog_uuid = instance.uuid
    try:
        catalog_client = EnterpriseCatalogApiClient()
        catalog_client.delete_enterprise_catalog(catalog_uuid)
    except NotConnectedToOpenEdX as exc:
        logger.exception(
            'Unable to delete Enterprise Catalog {}'.format(str(catalog_uuid)),
            exc_info=exc
        )

    customer = instance.enterprise_customer
    for channel in INTEGRATED_CHANNELS:
        if channel.objects.filter(enterprise_customer=customer, active=True).exists():
            logger.info(
                f"Catalog {catalog_uuid} deletion is linked to an active integrated channels config, running the mark"
                f"orphan content audits task"
            )
            mark_orphaned_content_metadata_audit.delay()
            break


@receiver(COURSE_ENROLLMENT_CHANGED)
def course_enrollment_changed_receiver(sender, **kwargs):     # pylint: disable=unused-argument
    """
    Handle when a course enrollment is (de/re)activated.

    Importantly, if a student.CourseEnrollment is being reactivated, take this opportunity to atomically reactivate
    the corresponding EnterpriseCourseEnrollment.
    """
    enrollment = kwargs.get('enrollment')
    enterprise_enrollment = models.EnterpriseCourseEnrollment.objects.filter(
        course_id=enrollment.course.course_key,
        enterprise_customer_user__user_id=enrollment.user.id,
    ).first()
    if enterprise_enrollment and enrollment.is_active:
        enterprise_enrollment.set_unenrolled(False)
    # Note: If the CourseEnrollment is being flipped to is_active=False, then this handler is a no-op.
    # In that case, the `enterprise_unenrollment_receiver` signal handler below will run.


@receiver(COURSE_UNENROLLMENT_COMPLETED)
def enterprise_unenrollment_receiver(sender, **kwargs):     # pylint: disable=unused-argument
    """
    Mark the EnterpriseCourseEnrollment object as unenrolled when a user unenrolls from a course.
    """
    enrollment = kwargs.get('enrollment')
    enterprise_enrollment = models.EnterpriseCourseEnrollment.objects.filter(
        course_id=enrollment.course.course_key,
        enterprise_customer_user__user_id=enrollment.user.id,
    ).first()
    if enterprise_enrollment:
        enterprise_enrollment.set_unenrolled(True)


def create_enterprise_enrollment_receiver(sender, instance, **kwargs):     # pylint: disable=unused-argument
    """
    Watches for post_save signal for creates on the CourseEnrollment table.

    Spin off an async task to generate an EnterpriseCourseEnrollment if appropriate.
    """
    if kwargs.get('created') and instance.user:
        user_id = instance.user.id
        # NOTE: there should be _at most_ 1 EnterpriseCustomerUser record  with `active=True`
        active_ecus_for_user = models.EnterpriseCustomerUser.objects.filter(user_id=user_id, active=True)
        ecu = active_ecus_for_user.first()
        if not ecu:
            # nothing to do here
            return
        if len(active_ecus_for_user) > 1:
            logger.warning(
                'User %s has more than 1 active EnterpriseCustomerUser object. Continuing with course enrollment'
                'for course %s but the enrollment may end up associated with an incorrect EnterpriseCustomerUser',
                user_id,
                instance.course_id,
            )

        # Number of seconds to tell celery to wait before the `create_enterprise_enrollment`
        # task should begin execution.
        countdown = getattr(settings, 'CREATE_ENTERPRISE_ENROLLMENT_TASK_COUNTDOWN', DEFAULT_COUNTDOWN)

        def submit_task():
            """
            In-line helper to run the create_enterprise_enrollment task on commit.
            """
            logger.info((
                "User %s is an EnterpriseCustomerUser. Spinning off task to check if course is within User's "
                "Enterprise's EnterpriseCustomerCatalog."
            ), user_id)
            task_args = (str(instance.course_id), ecu.id)
            # Submit the task with a countdown to help avoid possible race-conditions/deadlocks
            # due to external processes that read or write the same
            # records the task tries to read or write.
            create_enterprise_enrollment.apply_async(task_args, countdown=countdown)

        # This receiver might be executed within a transaction that creates an ECE record.
        # Ensure that the task is only submitted after a commit tasks place, because
        # the task first checks if that ECE record exists and exits early, which we want it
        # to do before later attempting to *create* the same record (which could lead to a race-condition error).
        transaction.on_commit(submit_task)


@receiver(pre_save, sender=models.EnterpriseCustomerSsoConfiguration)
def generate_default_orchestration_record_display_name(sender, instance, **kwargs):  # pylint: disable=unused-argument
    """
    Ensure that the display_name field is populated with a default value if it is not provided while creating.
    """
    if not models.EnterpriseCustomerSsoConfiguration.objects.filter(pk=instance.pk).exists():
        if instance.display_name is None:
            num_records_for_customer = models.EnterpriseCustomerSsoConfiguration.objects.filter(
                enterprise_customer=instance.enterprise_customer,
            ).count()
            instance.display_name = f'SSO-config-{instance.identity_provider}-{num_records_for_customer + 1}'


def retire_user_from_pending_enterprise_customer_user(sender, user, retired_email, **kwargs):  # pylint: disable=unused-argument
    """
    Handle USER_RETIRE_LMS_CRITICAL signal: retire the learner's pending learner and admin invites.

    With the ``enterprise.retirement_receivers_v2`` flag on, every pending invite (and its history) for the
    ``original_email`` the LMS sends is blanked and deleted, see ``enterprise.retirement``. The learner's
    ``user.email`` is already the retired value when this signal is sent, so it cannot be used to match invites.
    LMS versions that don't send ``original_email`` are left untouched and a warning is logged.

    With the flag off, the previous behaviour is kept: records matching ``user.email`` get the retired email.

    Idempotent: a second call finds nothing to change.
    """
    if RETIREMENT_RECEIVERS_V2.is_enabled():
        original_email = kwargs.get('original_email')
        if not original_email:
            logger.warning(
                '[Learner Retirement] USER_RETIRE_LMS_CRITICAL did not include original_email for lms_user_id=%s; '
                'pending enterprise invites were not retired.',
                user.id,
            )
            return
        counts = retire_pending_invites_for_email(original_email)
        logger.info('[Learner Retirement] Retired pending enterprise invites for lms_user_id=%s: %s', user.id, counts)
        return

    if user.email != retired_email:
        # No emails in the log: it would map the learner's original email to the retired one.
        logger.info("Retiring PendingEnterpriseCustomerUser email records for lms_user_id=%s", user.id)
    models.PendingEnterpriseCustomerUser.objects.filter(
        user_email=user.email,
    ).exclude(
        user_email=retired_email,
    ).update(user_email=retired_email)


def retire_enterprise_roles_and_group_memberships(sender, user, **kwargs):  # pylint: disable=unused-argument
    """
    Handle USER_RETIRE_LMS_CRITICAL signal: delete the learner's enterprise role assignments and group memberships.

    Behind the ``enterprise.retirement_receivers_v2`` flag; with it off, nothing changes. See
    ``enterprise.retirement.retire_roles_and_group_memberships``. Logs only counts and ``lms_user_id``.
    """
    if not RETIREMENT_RECEIVERS_V2.is_enabled():
        return
    counts = retire_roles_and_group_memberships(user.id)
    logger.info(
        '[Learner Retirement] Deleted enterprise role assignments and group memberships for lms_user_id=%s: %s',
        user.id,
        counts,
    )


def _unlink_enterprise_user_from_idp(request: HttpRequest, user: AbstractUser, idp_backend_name: str) -> None:
    """
    Un-links learner from their enterprise identity provider.

    Note: despite the name, this also flips ``EnterpriseCustomerUser.linked``
    to ``False``, severing the learner's enterprise membership entirely -- not
    just their IdP association.  Re-linking is not learner-self-service and
    requires admin intervention via the enterprise customer API or Django
    admin. This is legacy behavior preserved during a refactor; whether it was
    a conscious product decision is unclear.

    Args:
        request: The current HTTP request.
        user (User): User who initiated disconnect request.
        idp_backend_name (str): Name of identity provider's backend.
    """
    logger.info(
        '[ENTERPRISE] _unlink_enterprise_user_from_idp called for user_id=%s, backend=%s',
        user.id, idp_backend_name,
    )
    enterprise_customer = enterprise_customer_for_request(request)
    if enterprise_customer:
        enabled_providers = Registry.get_enabled_by_backend_name(idp_backend_name)
        provider_ids = [enabled_provider.provider_id for enabled_provider in enabled_providers]
        enterprise_customer_idps = models.EnterpriseCustomerIdentityProvider.objects.filter(
            enterprise_customer__uuid=enterprise_customer['uuid'],
            provider_id__in=provider_ids
        )

        if enterprise_customer_idps:
            try:
                # Unlink user email from each Enterprise Customer.
                for enterprise_customer_idp in enterprise_customer_idps:
                    models.EnterpriseCustomerUser.objects.unlink_user(
                        enterprise_customer=enterprise_customer_idp.enterprise_customer,
                        user_email=user.email,
                    )
            except (models.EnterpriseCustomerUser.DoesNotExist, models.PendingEnterpriseCustomerUser.DoesNotExist):
                pass


def handle_social_auth_disconnect(
    sender: type,  # pylint: disable=unused-argument
    *,  # Force everything that follows to be a keyword argument.
    request: HttpRequest,
    user: AbstractUser,
    saml_backend: SAMLAuth,
    **kwargs: Any,
) -> None:
    """
    Handle SAMLAccountDisconnected signal to unlink enterprise user from IdP.

    Arguments:
        sender: the class that sent the signal (unused).
        request: the HTTP request during which the disconnect occurred.
        user: the Django User disconnecting the social auth account.
        saml_backend: the SAML auth backend instance.
        **kwargs: forward-compatible catch-all.
    """
    if not getattr(settings, 'ENABLE_ENTERPRISE_INTEGRATION', False):
        return
    _unlink_enterprise_user_from_idp(request, user, saml_backend.name)


@receiver(post_save, sender=models.EnterpriseCourseEnrollment)
def update_dsc_cache_on_course_enrollment(sender, instance, **kwargs):  # pylint: disable=unused-argument
    """
        clears data_sharing_consent_needed cache after Enterprise Course Enrollment
    """
    clear_data_consent_share_cache(
        instance.enterprise_customer_user.user_id,
        instance.course_id,
        str(instance.enterprise_customer_user.enterprise_customer.uuid)
    )


@receiver(pre_save, sender=models.EnterpriseCustomer)
def update_dsc_cache_on_enterprise_customer_update(sender, instance, **kwargs):
    """
        clears data_sharing_consent_needed cache after enable_data_sharing_consent flag is changed.
    """
    old_instance = sender.objects.filter(pk=instance.uuid).first()
    if old_instance:   # instance already exists, so it's updating.
        new_value = instance.enable_data_sharing_consent
        old_value = old_instance.enable_data_sharing_consent
        if new_value != old_value:
            kwargs = {'enterprise_customer_uuid': str(instance.uuid)}
            result = clear_enterprise_customer_data_consent_share_cache.apply_async(kwargs=kwargs)
            logger.info("DSC: Created {task_name}[{task_id}] with arguments {kwargs}".format(  # noqa: UP032
                task_name=clear_enterprise_customer_data_consent_share_cache.name,
                task_id=result.task_id,
                kwargs=kwargs,
            ))


def handle_enterprise_learner_passing_grade(sender, user, course_id, **kwargs):  # pylint: disable=unused-argument
    """
    Listen for a learner passing a course, transmit data to relevant integrated channel
    """
    if is_enterprise_learner(user):
        kwargs = {
            'username': str(user.username),
            'course_run_id': str(course_id)
        }

        transmit_single_learner_data.apply_async(kwargs=kwargs)


def handle_enterprise_learner_subsection(sender, user, course_id, subsection_id, subsection_grade, **kwargs):  # pylint: disable=unused-argument
    """
    Listen for an enterprise learner completing a subsection, transmit data to relevant integrated channel.
    """
    if is_enterprise_learner(user):
        kwargs = {
            'username': str(user.username),
            'course_run_id': str(course_id),
            'subsection_id': str(subsection_id),
            'grade': str(subsection_grade),
        }

        transmit_single_subsection_learner_data.apply_async(kwargs=kwargs)


def refund_order_voucher(sender, course_enrollment, skip_refund=False, **kwargs):  # pylint: disable=unused-argument
    """
        Call the /api/v2/enterprise/coupons/create_refunded_voucher/ API to create new voucher and assign it to user.
    """

    if skip_refund:
        return
    if not course_enrollment.refundable():
        return
    if not course_enrollment.is_order_voucher_refundable():
        return
    if not models.EnterpriseCourseEnrollment.objects.filter(
        enterprise_customer_user__user_id=course_enrollment.user_id,
        course_id=str(course_enrollment.course.id)
    ).exists():
        return

    service_user = User.objects.get(username=settings.ECOMMERCE_SERVICE_WORKER_USERNAME)

    # TODO: Replace ecommerce_api_client with get_ecommerce_api_client after completing ENT-6112
    # https://2u-internal.atlassian.net/browse/ENT-6112
    client = ecommerce_api_client(service_user)
    order_number = course_enrollment.get_order_attribute_value('order_number')
    if order_number:
        error_message = "Encountered {} from ecommerce while creating refund voucher. Order={}, enrollment={}, user={}"
        try:
            client.enterprise.coupons.create_refunded_voucher.post({"order": order_number})
        except HttpClientError as ex:
            logger.info(
                error_message.format(type(ex).__name__, order_number, course_enrollment, course_enrollment.user)
            )
        except Exception as ex:  # pylint: disable=broad-except
            logger.exception(
                error_message.format(type(ex).__name__, order_number, course_enrollment, course_enrollment.user)
            )
