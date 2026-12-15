Change Log
==========

..
   All enhancements and patches to edx-enterprise will be documented
   in this file.  It adheres to the structure of http://keepachangelog.com/ ,
   but in reStructuredText instead of Markdown (for ease of incorporation into
   Sphinx documentation and the PyPI description). Additionally, we no longer
   track the date here since PyPi has its own history of dates based on when
   the package is published.

   This project adheres to Semantic Versioning (http://semver.org/).

.. There should always be an "Unreleased" section for changes pending release.

Unreleased
----------
* feat: With the new ``enterprise.show_failed_self_paced_runs_as_completed`` waffle flag on (off by default), the
  learner portal dashboard shows a self-paced course run as Completed once a learner in a certificate mode has
  submitted every graded problem, no content is left to release, and their grade is below passing (ENT-12540)
* fix: Check SAML metadata redirects and resolved hostnames (GHSA-qm89-wj8j-vgw5)
* feat: Behind the new ``enterprise.retirement_receivers_v2`` waffle flag, learner retirement blanks and deletes
  the learner's pending learner and admin invites with their pending group memberships and history, and redacts
  their Django admin log entries, matched on the ``original_email`` that ``USER_RETIRE_LMS_CRITICAL`` now sends
  (ENT-12474)
* feat: Add the ``purge_unaccepted_pending_invites`` management command, which removes pending learner and admin
  invites not accepted within 90 days, keeping learner invites with recent activity (re-sent, or a pending enrollment
  or group membership added or changed, for example by re-enrolling or adding the learner back to a group) or a kept
  admin invite.
  Each batch checks this again, with the invites locked, right before removing them, so an invite used while the
  command runs is kept; ``--sleep`` must be finite and 0 or more.
  With the ``enterprise.retirement_receivers_v2`` flag on, ``remove_expired_pending_group_memberships`` removes the
  invite of an expired membership only when the invite is also unused under the same rules, and blanks it before
  deleting it, and a membership restored by adding the learner back to the group is not expired; with the flag off it
  keeps its previous behaviour. Adding a removed learner back to a group now updates the membership's ``modified``,
  and adding a pending learner again (``EnterpriseCustomerUserManager.link_user``, as on the admin "Manage Learners"
  page) updates the invite's ``modified``, so both count as a use. Turn the flag on with "Everyone: Yes": a management
  command sees it as on only when it is on for everyone (ENT-12474)
* feat: Behind the ``enterprise.retirement_receivers_v2`` waffle flag, learner retirement also deletes the learner's
  enterprise role assignments (system-wide, with history, and feature roles) and the group memberships of their
  enterprise links (with history, admin log entries redacted), and the learner role is not granted again when a
  retired learner's link is saved or by the ``backfill_learner_role_assignments`` command. The retirement logs of the
  consent and pending-invite receivers no longer include the original and retired username or email (ENT-12476)

[9.2.1] - 2026-11-17
---------------------
* fix: The SSO configuration admin's "Mark as Configured" action and a successful
  orchestration callback now clear ``errored_at``, so the admin portal stops showing
  manually fixed SSO configurations as failed (ENT-12468)

[9.2.0] - 2026-11-16
---------------------
* feat: Add the ``enterprise.personalized_search_enabled`` waffle flag (#2737)
* chore: Allow installation on Python 3.11; ``requires-python`` is now ``>=3.11`` (#2743)

[9.1.0] - 2026-11-03
---------------------
* feat: Modernize packaging: metadata moves into ``pyproject.toml``, dependencies are
  managed with uv, releases are published by python-semantic-release, and the code
  moves to a ``src/`` layout (#2654). This release requires Python >=3.12.

[9.0.0] - 2026-10-30
---------------------
* feat!: Moves openedx-platform's ``openedx.features.enterprise_support`` module into this
  repo as ``enterprise.platform_support``, so the platform copy can be deleted and
  edx-enterprise is closer to being an optional platform dependency (ENT-11576)

[8.18.0] - 2026-10-08
----------------------
* feat: grant implied data sharing consent for enterprise customers with externally managed consent,
  so their enrollments are included in learner progress reporting. Adds the ``backfill_implied_dsc_records``
  management command to create the missing consent records for existing enrollments (ENT-12258)

[8.17.0] - 2026-09-29
----------------------
* feat: Add ``enterprise_learner_generic_name`` and ``enterprise_learner_portal_link``
  pluggable override implementations for the platform's branding API, so the LMS header,
  user dropdowns and progress page no longer import from ``enterprise_support`` (ENT-12353)

[8.16.0] - 2026-09-28
----------------------
* feat: remove the ``EnterpriseEnrollmentViewProcessor`` pipeline step.
  It was designed to replace platform logic which handled a code path that ONLY
  served Enterprise Coupon fulfillment. Coupons, however, were sunsetted in
  September 2025, so there was never any point in creating the pipeline step in
  the first place. (ENT-12366)

[8.15.0] - 2026-09-21
----------------------
* feat: Add ``enterprise_suggested_course_url`` pluggable override implementation for the
  program nudge email's suggested course link, so the platform's
  ``send_program_course_nudge_email`` command no longer imports from ``enterprise_support``
  (ENT-12352)

[8.14.0] - 2026-09-16
----------------------
* feat: Add ``ActivationEmailEnterpriseContextEnricher`` pipeline step for the
  ``AccountActivationEmailContextGenerated`` filter (ENT-11816)

[8.13.0] - 2026-09-14
----------------------
* Changed ``SupportEnterpriseEnrollmentDataInjector`` to accept/return the full enrollments list
  and attach enterprise course enrollment data to each matching enrollment dict in place, instead
  of returning a separate dict keyed by course_id that the platform had to zip back together itself

[8.12.0] - 2026-09-08
----------------------
* feat: add SupportEnterpriseEnrollmentDataInjector pipeline step (ENT-11574)

[8.11.0] - 2026-09-10
----------------------
* fix: change SupportContactEnterpriseTagStep to accept/return full context (ENT-11574)

[8.10.0] - 2026-09-08
----------------------
* feat: add SupportContactEnterpriseTagStep pipeline step (ENT-11574)

[8.9.4] - 2026-08-27
---------------------
* fix: add Django admin helper text for ``enable_demo_data_for_analytics_and_lpr`` explaining that
  demo data only appears when the enterprise user is also registered as an admin on the analytics
  demo portal

[8.9.3] - 2026-08-24
---------------------
* feat: Implement ``OVERRIDE_PROGRAMS_GET_ENTERPRISE_COURSE_IDS`` pluggable override to enhance programs API

  * Implement an override for the pluggable override ``OVERRIDE_PROGRAMS_GET_ENTERPRISE_COURSE_IDS``
    so the programs listing endpoint can narrow a learner's enrollments to a single enterprise
    customer without importing enterprise models. (ENT-11575)

[8.9.2] - 2026-08-21
---------------------
* build: unpin pip-tools in constraints.txt
* fix: configure pii-terms to unblock pylint after edx-lint 6.2.0 upgrade

[8.9.1] - 2026-08-13
---------------------
* fix: filter non-consented enrollments from People Management [ENT-12136]

[8.9.0] - 2026-08-10
---------------------
* feat: add non-production portal banner configuration

[8.8.0] - 2026-08-07
---------------------
* feat: add pipeline steps for logistration filters

[8.7.3] - 2026-07-27
---------------------
* feat: add multiple SSO tenants during devstack provisioning

  * The real reason for the version bump: Added ``assign_system_wide_enterprise_role`` management command and updated other ones.

[8.7.2] - 2026-07-27
---------------------
* chore: upgrade python requirements

[8.7.1] - 2026-07-17
---------------------
* fix: hard delete EnterpriseGroup records instead of soft deleting them (ENT-12073)

[8.7.0] - 2026-07-16
---------------------
* feat: add CalculateEnterpriseDiscountedPrice pipeline step

[8.6.0] - 2026-07-16
---------------------
* feat: add ``enable_people_management`` flag to EnterpriseCustomer to display the people management page

[8.5.0] - 2026-07-10
---------------------
* feat: add pluggable override for learner home enterprise customer lookup

[8.4.0] - 2026-07-08
---------------------
* feat: add EnterpriseEnrollmentViewProcessor pipeline step for CourseEnrollmentViewStarted filter (ENT-11570)

[8.3.0] - 2026-06-30
---------------------
* feat: add enterprise.use_algolia_index_v2 waffle flag and expose it in the enterprise_features API response

[8.2.0] - 2026-06-22
---------------------
* feat: add DiscountEligibilityStep pipeline step

[8.1.2] - 2026-06-23
---------------------
* fix: change enable_credit_and_industry_pathways default to true

[8.1.1] - 2026-06-18
---------------------
* refactor: reorganize helper functions into model-dependent and model-independent to break an import cycle

[8.1.0] - 2026-06-17
---------------------
* feat: add courseware-access pipeline steps

[8.0.19] - 2026-06-16
---------------------
* feat: Add the ``enable_credit_and_industry_pathways`` field for EnterpriseCustomer

[8.0.18] - 2026-06-12
---------------------
* fix: downgrade notification banner log level from error to debug for expected missing-request exceptions

[8.0.17] - 2026-06-05
---------------------
* fix: format integration and SSO configuration created/modified datetimes as ISO-8601

[8.0.16] - 2026-06-02
---------------------
* feat: remove enterprise_invite_admins_enabled feature flag and related conditional behavior (ENT-11269)

[8.0.15] - 2026-05-15
---------------------
* feat: add GradeEventContextEnricher pipeline step for grade analytics (ENT-11563)

[8.0.14] - 2026-05-14
---------------------
* feat: Add basic logging for all enterprise filter pipeline steps (ENT-11830)

[8.0.13] - 2026-05-14
---------------------
* feat: own OPEN_EDX_FILTERS_CONFIG injection in enterprise and consent plugin_settings (ENT-11830)

[8.0.12] - 2026-05-13
---------------------
* fix: dashboard filter step now fetches the live request via crum instead of expecting it in the filter context (ENT-11569)

[8.0.11] - 2026-05-12
---------------------
* fix: populate name as blank in Invite Admin list view for pending customer admin (ENT-11811)

[8.0.10] - 2026-05-11
---------------------
* feat: account for data sharing consent settings and mark unenrolled courses in admin enrollment viewset

[8.0.9] - 2026-05-07
---------------------
* fix: populate name in Invite Admin list view (ENT-11811)

[8.0.8] - 2026-05-06
---------------------
* feat: extra logging for enterprise email association pipeline step

[8.0.7] - 2026-05-06
---------------------
* feat: add pluggable override for course home progress username obfuscation

[8.0.6] - 2026-05-05
---------------------
* fix: gate plugin_settings on ENABLE_ENTERPRISE_INTEGRATION

[8.0.5] - 2026-05-04
---------------------
* feat: add TPA pipeline step and social auth disconnect handler

[8.0.4] - 2026-05-05
---------------------
* feat: extend manage enterprise customer admins permission to the enterprise_openedx_operator role

[8.0.3] - 2026-04-29
---------------------
* feat: adding the missing consent_required_courses injection

[8.0.2] - 2026-04-27
---------------------
* feat: add ai pathways operator waffle flag

[8.0.1] - 2026-04-27
---------------------
* feat: add DashboardContextEnricher pipeline step for student dashboard filter

[8.0.0] - 2026-04-22
---------------------
* feat!: Drop management commands that dependend on the snowflake-connector

[7.0.7] - 2026-04-24
---------------------
* fix: update social media links for email compatibility

[7.0.6] - 2026-04-22
---------------------
* fix: Block SSRF in SAML metadata URL fetching (GHSA-64cv-vxpr-j6vc)

[7.0.5] - 2026-04-21
---------------------
* fix: restrict invite and delete enterprise admin endpoints to provisioning admin and enterprise admin roles only

[7.0.4] - 2026-04-15
---------------------
* fix: [SAML Views] Accept an "enterprise_customer_uuid" query param (instead of "enterprise-id")

[7.0.3] - 2026-04-15
---------------------
* feat: add migration for enable_academies default value change (ENT-11220)

[7.0.2] - 2026-04-14
---------------------
* feat: enable academies by default for customers (ENT-11220)

[7.0.1] - 2026-04-08
---------------------
* feat: add SAML provider admin API and migrate SAML utilities

[7.0.0] - 2026-04-07
---------------------
* chore: drop Python 3.11 support

[6.8.6] - 2026-04-07
---------------------
* fix: allow deletion of inactive enterprise admin users (ENT-11714)

[6.8.5] - 2026-03-31
---------------------
* feat: add AccountSettingsEnterpriseReadOnlyFieldsStep pipeline step (ENT-11510)

[6.8.4] - 2026-03-31
--------------------
* fix: hard delete customer admin records from API

[6.8.3] - 2026-03-27
---------------------
* fix: Move settings reads out of AppConfig, into consumers

[6.8.2] - 2026-03-26
---------------------
* feat: add admin invite reminder emails (ENT-11581)

[6.8.1] - 2026-03-25
---------------------
* fix: also register enterprise and consent as CMS plugins (ENT-11663)

[6.8.0] - 2026-03-24
---------------------
* feat: register enterprise and consent as openedx LMS plugins (ENT-11663)

[6.7.0] - 2026-03-10
---------------------
* feat: Invite admin endpoints with validation  (ENT-11238)

[6.6.9] - 2026-03-10
---------------------
* fix: handle duplicate enterprise group name validation error (ENT-11506)

[6.6.8] - 2026-03-05
---------------------
* feat: moving retirement code to edx-enterprise

[6.6.7] - 2026-03-04
---------------------
* feat: expose admin list endpoint with search and pagination

[6.6.6] - 2026-02-20
---------------------
* feat: Implement soft delete for admins

[6.6.5] - 2026-02-24
---------------------
* build: remove pinned pip now that pip-tools supports pip 26.0
* chore: upgrade python requirements

[6.6.4] - 2026-02-04
---------------------
* build: upgrade python deps, pin pylint<4

[6.6.3] - 2026-02-03
---------------------
* feat: filter organization members API to return only learners

[6.6.2] - 2026-01-15
---------------------
* feat: add a waffle flag for invite admins

[6.6.1] - 2026-01-09
---------------------
* fix: issue regarding the gettext package in atlas translations flow

[6.6.0] - 2026-01-08
---------------------
* feat: added atlas translations flow in enterprise app

[6.5.7] - 2025-11-28
---------------------
* feat: fetch SAP user id by remote_id_field_name

[6.5.6] - 2025-11-26
---------------------
* chore: upgrade python requirements

[6.5.5] - 2025-11-24
---------------------
* feat: Add ability to load integrations from new channel integrations app

[6.5.4] - 2025-11-13
---------------------
* fix: pin `pip<25.3` to resolve make upgrade build failure
* See issue https://github.com/openedx/public-engineering/issues/440 for details.

[6.5.3]
-------
* chore: upgrade python requirements

[6.5.2]
-------
* chore: upgrades python requirements

[6.5.1]
--------
* chore: Added a toggle to disable legacy integrated channels endpoints in Enterprise.

[6.5.0]
--------
* feat: add endpoint to provision a customer admin

[6.4.5]
--------
* chore: upgrades python requirements

[6.4.4]
--------
* chore: upgrades python requirements

[6.4.3]
--------
* fix: changes enterprise customer user dropdown to raw id to not break admin page

[6.4.2]
--------
* chore: upgrades python requirements

[6.4.1]
--------
* fix: Moodle configuration updates were not being saved correctly

[6.4.0]
-------
* feat: decouple ecommerce dependencies with graceful fallback

  * Add error handling for ecommerce API calls in admin enrollment flow
  * Disable ecommerce heartbeat checks in service monitoring
  * Make order creation optional with warning logs instead of failures
  * Redirect program enrollment to dashboard instead of basket page
  * Update tests to reflect ecommerce service decoupling changes

[6.3.4]
--------
* fix: add migration for Django 5.2 support in edx-platform

[6.3.3]
--------
* chore: upgrades python requirements

[6.3.2]
--------
* fix: upgrade djangorestframework and skip automatic validators

[6.3.1]
--------
* feat: Add django admin interface for EnterpriseCustomerAdmin

[6.3.0]
--------
* fix: Remove django-simple-history package constraint.

[6.2.18]
--------
* fix: Logged response received from XAPI in logs to debug the XAPI transmission issues.

[6.2.17]
--------
* fix: Added response received from XAPI in logs to debug the XAPI transmission issues.

[6.2.16]
--------
* chore: upgrades python requirements

[6.2.15]
--------
* fix: Added more logs to debug the XAPI transmission issues.

[6.2.14]
--------
* chore: upgrades python requirements

[6.2.13]
--------
* feat: adds EDIT_HIGHLIGHTS_ENABLED toggle

[6.2.12]
--------
* chore: upgrades python requirements

[6.2.11]
--------
* chore: upgrades python requirements

[6.2.10]
--------
* fix: update pbkdf2 to address security vulnerability

[6.2.9]
--------
* chore: upgrades python requirements

[6.2.8]
--------
* chore: upgrades python requirements

[6.2.7]
--------
* feat: adds last login to EnterpriseCustomerAdmin records

[6.2.6]
--------
* chore: upgrades python requirements

[6.2.5]
--------
* feat: adds OnboardingFlow model to django


[6.2.4]
--------
* feat: creates EnterpriseCustomerAdmin records for EnterpriseCustomerUsers with admin roles

[6.2.3]
--------
* chore: upgrades python requirements

[6.2.2]
* fix: fix RenameIndex migrations to also handle Django Model level analysis
* Context: This fixes the issue where `makemigrations` was regenerating RenameIndex migrations after Django 5.2 support was added in release 6.1.0

[6.2.1]
* refactor: restrict EnterpriseCustomerAdminViewSet to GET and PATCH methods only

[6.2.0]
--------
* feat: Added default as True for data sharing consent in the EnterpriseCustomer model.

[6.1.2]
--------
* fix: fix unit tests that broke due to ``path()`` returning UUID objects

[6.1.1]
--------
* chore: upgrades python requirements

[6.1.0]
--------
* feat: Added Support for Django 5.2

[6.0.4]
--------
* feat: add `enterprise-sso-user-info/` API endpoint

[6.0.3]
--------
* fix: prevents group removal email notifications when catalog_uuid is missing

[6.0.2]
--------
* feat: adds enable_learner_credit_message_box field to EnterpriseCustomer model

[6.0.1]
--------
* feat: adding EnterpriseCustomerAdmin creation to post save signal

[6.0.0]
--------
* chore: add python 3.12 support and drop python 3.8 support

[5.13.7]
---------
* feat: adds ENTERPRISE_ADMIN_ONBOARDING toggle, removes obsolete groups toggles

[5.13.6]
---------
* fix: flex groups reject enrollments from outside the org

[5.13.5]
---------
* chore: upgrades python requirements

[5.13.4]
---------
* feat: adds EnterpriseCustomerAdminViewSet

[5.13.3]
--------
* fix: fixed chat_completion endpoint to handle Xpert AI v2 response correctly.

[5.13.2]
--------
* fix: create migration for unmanage django model that points at DB view.

[5.13.1]
--------
* fix: enterprise-customer-support sorting/pagination using view

[5.13.0]
--------
* feat: adds EnterpriseCustomerAdmin model

[5.12.10]
---------
* fix: fixes datetime attribute error

[5.12.9]
--------
* fix: sync ecu table user_fk changes with django

[5.12.8]
--------
* fix: fixing enrollments bug in members endpoint

[5.12.7]
--------
* feat: adding OnboardingFlow model

[5.12.6]
--------
* chore: remove debug logs

[5.12.5]
--------
* chore: added logs for debuging

[5.12.4]
--------
* fix: fixed the migrations to support postgresql
* chore: added github action to test migrations with postgresql

[5.12.3]
--------
* chore: upgrade elliptic to 6.6.1

[5.12.2]
--------
* fix: assign_learners unpack args dictionary before using in query filter

[5.12.1]
--------
* fix: assign_learners use case insensitive lookup with received email addresses

[5.12.0]
--------
* feat. updated the _get_course_run_url to pass external_identifier as a parameter

[5.11.1]
--------
* fix: move BrazeClient import warning to ``BrazeAPIClient.__init__()``.

[5.11.0]
--------
* feat: Add foreign key to field `user_fk` of `EnterpriseCustomerUser` model. Part 5 of adding auth_user as a foreign key.
* Important: If you want to avoid downtime for a large EnterpriseCustomerUser table, you must ensure that no entries in that table are NULL (but the field remains nullable). To do this, deploy https://github.com/openedx/edx-enterprise/pull/2341 first and run the management command as defined there.

[5.10.3]
--------
* fix: add group_uuid to group membership endpoint payload

[5.10.2]
--------
* feat: add user_id filter ability to customer members endpoint

[5.10.1]
--------
* fix: defensively import edx-braze-client so that tests in the edx-platform CI context won't raise ``ImportErrors``.

[5.10.0]
--------
* build: remove edx-braze-client from ``base.in`` dependencies.

[5.9.2]
--------
* fix: sleep time argument in ecu backfill management command

[5.9.1]
--------
* fix: adjust management command added in release 5.8.5 so it also backfills historical table

[5.9.0]
--------
* feat: creates an endpoint for admin to view a learner's course enrollments.

[5.8.5]
--------
* feat: add management command to backfill `user_fk` values in `EnterpriseCustomerUser` model. Part 3 of adding auth_user as a foreign key.

[5.8.4]
--------
* chore: upgrade python requirements.

[5.8.3]
--------
* chore: migrate Xpert API to v2 for analytics_summary endpoint.

[5.8.2]
--------
* feat: add index to `user_fk` in `EnterpriseCustomerUser` model. Part 2 of adding auth_user as a foreign key.

[5.8.1]
--------
* feat: add field `user_fk` to `EnterpriseCustomerUser` model. Part 1 of adding auth_user as a foreign key.

[5.8.0]
--------
* feat: exposes Waffle flag for MFEs' incremental migration to querying Algolia with non-enterprise-specific data

[5.7.0]
--------
* feat: adds endpoint to list group memberships for a learner

[5.6.12]
--------
* chore: Upgrade Python requirements

[5.6.11]
---------
* feat: add a waffle flag for the learner profile view in admin portal

[5.6.10]
--------
* fix: cast datetime.datetime to DateTimeField as required by Coalesce()

[5.6.9]
--------
* fix: Do NOT skip validating intentions which have NO related catalog queries

[5.6.8]
--------
* chore: Upgrade Python requirements

[5.6.7]
--------
* fix: gracefully handle case where intention has no related catalogs

[5.6.6]
--------
* feat: new mgmt command to validate default enrollment intentions

[5.6.5]
--------
* fix: enrollment intention saves should not be blocked on catalog inclusion
* fix: use coerce_to_parent_course when fetching content for default enrollment intentions

[5.6.4]
--------
* fix: enterprise-customer-support should only return learners from given customer

[5.6.3]
--------
* feat: exclude unlinked member records from enterprise-customer-members and enterprise_group endpoints

[5.6.2]
--------
* fix: Add dry_run_mode_enabled field to SAP admin panel

[5.6.1]
--------
* fix: Log all learner transmission records.

[5.6.0]
--------
* feat: Adds sorting support to enterprise-customer-members endpoint

[5.5.2]
--------
* feat: Add page_size support to enterprise-customer-members endpoint

[5.5.1]
--------
* fix: Fixed the query fetching enterprise customer members

[5.5.0]
-------
* feat: introduce Waffle flag for enabling the Learner Portal BFF API.

[5.4.2]
--------
* feat: Added a management command to update the Social Auth UID's for an enterprise.

[5.4.1]
-------
* fix: The default enrollment ``learner_status`` view now considers intended courses
  from which the requested user has unenrolled as no-longer realizable.

[5.4.0]
-------
* chore: Update python requirements.

[5.3.1]
-------
* fix: rely on single constant to define course mode priority order (i.e., ensure all enrollable modes are considered; previously missing honor mode in `enroll_learners_in_courses`).
* fix: prevent fetching catalog list without a resolved course run in the property `applicable_enterprise_catalog_uuids` within `DefaultEnterpriseEnrollmentIntention`.

[5.3.0]
--------
* refactor: Removed unused django setting.

[5.2.0]
--------
* feat: removed custom pagination for reporting configurations.

[5.1.0]
--------
* feat: update EnterpriseGroupMembershipSerializer to include learner course enrollment count
* feat: updated learner query to filter by full name

[5.0.0]
--------
* refactor: Removed `plotly_token/` API endpoint and related views from enterprise API.

[4.33.1]
--------
* feat: Creating enterprise customer members endpoint for admin portal

[4.33.0]
--------
* feat: Updated pagination for reporting configurations.

[4.32.3]
--------
* chore: Update python requirements.

[4.32.2]
--------
* fix: ensure admin_users in EnterpriseCustomerUserViewSet is correct.

[4.32.1]
--------
* feat: enable search filter on learner data transmission audit admin views for all integrated channels.

[4.32.0]
--------
* feat: create DefaultEnterpriseEnrollmentRealization objects in bulk enrollment API, when applicable.
* fix: Alter the realized_enrollment field in DefaultEnterpriseEnrollmentRealization to be a OneToOneField.
* fix: rename metadata field in DefaultEnterpriseEnrollmentIntentionLearnerStatusSerializer.

[4.31.2]
--------
* feat: add test cases for newly added unlink_self endpoint.

[4.31.1]
--------
* fix: fixed query for monthly_impact_report command.

[4.31.0]
--------
* feat: add new endpoint to unlink the logged in user.

[4.30.1]
--------
* fix: serialize best_mode_for_course_run field in DefaultEnterpriseEnrollmentIntentionSerializer.

[4.30.0]
--------
* feat: REST APIs for default-enterprise-enrollment-intentions

[4.29.0]
--------
* feat: Create django admin for default enrollments

[4.28.4]
--------
* feat: updating the character count for group name to 255

[4.28.3]
--------
* feat: removing all references of to-be-deleted field

[4.28.2]
--------
* fix: added content_title, progress_status in get_learner_data_records for derived classed of learner data exporters.

[4.28.1]
--------
* feat: making to-be-deleted model field nullable

[4.28.0]
--------
* feat: add default enrollment models

[4.27.3]
--------
* fix: Updating the EnterpriseGroup serializer with created variable

[4.27.2]
--------
* fix: updates `get_all_learners` to remove `_get_implicit_group_members`

[4.27.1]
--------
* chore: remove `replaces` sections from squashing migrations.

[4.27.0]
--------
* chore: Add index to the username field in the `Consent` model

[4.26.1]
--------
* feat: proxy login now redirects to LMS register page instead of login page

[4.26.0]
--------
* feat: add new field to EnterpriseGroup model and EnterpriseGroupSerializer

[4.25.19]
---------
* feat: remove logging to debug SAP SuccessFactors transmission issues

[4.25.18]
---------
* chore: requirement updates

[4.25.17]
---------
* feat: add pagination to the support tool customer list

[4.25.16]
---------
* feat: add a waffle flag for enterprise groups v2 feature

[4.25.15]
---------
* fix: Don't import HttpClientError from edx-rest-api-client

[4.25.14]
---------
* This version was incorretly tagged and so wasn't properly released.

[4.25.13]
----------
* feat: add logging to debug SAP SuccessFactors transmission issues

[4.25.12]
----------
* feat: add username query to enterprise customer user query

[4.25.11]
----------
* feat: add username query to enterprise customer user query

[4.25.10]
----------
* feat: update Enterprise Braze API key

[4.25.9]
----------
* fix: send LEARNER_CREDIT_COURSE_ENROLLMENT_REVOKED from the correct place.

[4.25.8]
----------
* feat: added migration for removing unencrypted client credentials

[4.25.7]
----------
* refactor: removed unencrypted credentials from sap config model

[4.25.6]
----------
* refactor: making unencrypted credentials nullable so after removing refs tests can run

[4.25.5]
----------
* feat: changing django enterprise customer summary columns

[4.25.4]
----------
* feat: replaced references from unencrypted to encrypted columns.
* feat: added data migration to populate encrypted columns.

[4.25.3]
----------
* feat: added encrypted client secret for SAP config

[4.25.2]
----------
* feat: added migration file for removing char field decrypted_secret

[4.25.1]
----------
* feat: removed char field decrypted_secret references

[4.25.0]
----------
* feat: emit learner credit unenrollment event

[4.24.0]
----------
* fix: customer sorting error in customer support tool endpoint and added user query param

[4.23.20]
----------
* feat: added migrations to remove client_id and client_secret from CanvasEnterpriseCustomerConfiguration

[4.23.19]
----------
* revert: added migrations to remove client_id and client_secret from CanvasEnterpriseCustomerConfiguration

[4.23.18]
----------
* revert: revert "altered decrypted_secret to be encrypted and made credentials nullable" in #2219

[4.23.17]
----------
* feat: added migrations to remove client_id and client_secret from CanvasEnterpriseCustomerConfiguration

[4.23.16]
----------
* feat: remove references to client_id and client_secret from CanvasEnterpriseCustomerConfiguration

[4.23.15]
----------
* feat: altered decrypted_secret to be encrypted and made credentials nullable

[4.23.14]
----------
* feat: populate encrypted client id and secret for canvas integration and remove references to unencrypted fields

[4.23.13]
----------
* feat: added encrypted columns for user credentials for SAP config

[4.23.12]
----------
* feat: feat: added encrypted client id and secret for canvas integration

[4.23.11]
----------
* feat: implement back-off and retry for SAP SuccessFactors

[4.23.10]
----------
* fix: 403 for provisioning-admins due to crum and middleware

[4.23.9]
----------
* feat: Add option to show soft deleted group memberships in django admin

[4.23.8]
----------
* feat: updating enterprise-customer-support endpoint

[4.23.7]
---------
* feat: add migration for model updateroleassignmentswithcustomersconfig

[4.23.6]
---------
* feat: replace PAs group based permission with edx-rbac

[4.23.5]
---------
* chore: requirement updates

[4.23.4]
---------
* refactor: added logs for data dog inspection for permission check in handler function.

[4.23.3]
---------
* fix: add missing migration for content_filter help text

[4.23.2]
---------
* test: pii check stage actually checks PII instead of not at all.

[4.23.1]
---------
* fix: don't allow saving duplicate EnterpriseCatalogQuery content_filter

[4.22.6]
----------
* feat: add created time to reponse

[4.22.5]
----------
* chore: requirement updates

[4.22.4]
----------
* feat: Adding enterprise-customer-support endpoint

[4.22.3]
----------
* bump enterprise to 4.22.3.

[4.22.2]
----------
* fix: Serializes `course_key` field from the federated-content-metadata, `CourseDetails` model within the `EnterpriseCourseEnrollmentSerializer`.

[4.22.1]
----------
* bump enterprise to 4.22.1.

[4.21.10]
----------
* created migration to create a system-wide enterprise role named `enterprise_provisioning_admin`.

[4.21.9]
---------
* fix: fixed search fetch crashing because of server taking too long for api request logs.

[4.21.8]
---------
* fix: fixed 500 error for search filter for api request logs in admin view.

[4.21.7]
---------
* feat: extend enterprise customer serializer to add detail for support tool

[4.21.6]
---------
* feat: add waffle flag for enterprise customer support tool

[4.21.5]
---------
* feat: allow PAs to access all enterprise customers

[4.21.4]
---------
* fix: Updates messaging on disable expiry for learner credit

[4.21.3]
---------
* chore: rename PAs django group name

[4.21.2]
---------
* feat: Updated EnterpriseCustomerSerializer to include additional fields

[4.21.1]
---------
* feat: add is_mobile transorfmer for CSOD content metadata exporter

[4.21.0]
---------
* refactor: replace openai usage with xpert api

[4.20.14]
---------
* chore: Update requirements

[4.20.13]
---------
* feat: added failed statuses for groups and new endpoint to update statuses

[4.20.12]
---------
* feat: added support for testing sftp connection inside ``EnterpriseCustomerReportingConfiguration`` instance.

[4.20.11]
---------
* fix: setting existing user group membership statuses

[4.20.10]
---------
* fix: fixing the status and datetime of removed group memberships

[4.20.9]
--------
* feat: Update permissions to grant access to provisioning admins

[4.20.8]
--------
* feat: atomically re-activate ECE when re-activating SCE
* feat: When listing unenrolled fulfillments, exclude ones with active enrollments

[4.20.7]
--------
* fix: add name from profile to group membership details

[4.20.6]
--------
* refactor: Removes ``career_engagement_network_message`` from ``EnterpriseCustomer``.

[4.20.5]
--------
* fix: submit the ``create_enterprise_enrollment`` task with a configurable countdown

[4.20.4]
--------
* feat: Populates ``learner_portal_sidebar_content`` in ``EnterpriseCustomer`` and removes references to old fields.

[4.20.3]
--------
* feat: Makes ``career_engagement_network_message`` field nullable in ``EnterpriseCustomer``.

[4.20.2]
--------
* fix: cancel-fulfillment endpoint is now idempotent

Additionally, this fixes a bug whereby users with the
``enterprise.can_manage_enterprise_fulfillment`` or
``enterprise.can_access_admin_dashboard`` permissions in at least
one enterprise could successfully authenticate against these endpoints
for *any* enterprise.

[4.20.1]
--------
* feat: Updating autocomplete field for Enterprise Group creation form

[4.20.0]
--------
* feat: Added a new field show_videos_in_learner_portal_search_results in the EnterpriseCustomer model.

[4.19.17]
---------
* feat: Adds new fields enable_learner_portal_sidebar_message and learner_portal_sidebar_content in EnterpriseCustomer.

[4.19.16]
---------
* feat: submit ``create_enterprise_enrollment`` task on commit

[4.19.15]
---------
* feat: added filtering for transmitted records using the is_transmitted column.

[4.19.14]
---------
* feat: reverts an errant 4.19.12

[4.19.13]
---------
* feat: added more integrated channels in mark_learner_transmissions_transmitted_true management command

[4.19.12]
---------
* feat: (reverted)

[4.19.11]
---------
* revert: Reversed the previous reversion of PR #2125, removing blackboard unencrypted columns again.

[4.19.10]
---------
* revert: revert "making blackboard unencrypted client credentials nullable" in #2126

[4.19.9]
--------
* feat: making unencrypted client credentials nullable, so they can be removed

[4.19.8]
--------
* chore: updated permission class ``IsInProvisioningAdminGroup`` for ``PendingEnterpriseCustomerAdminUser`` viewpoint and handled exceptions in serializer.

[4.19.7]
--------
* feat: schema level improvement in integrated-channels

[4.19.6]
--------
* feat: allowing for group members removal endpoint to support remove all

[4.19.5]
--------
* feat: replaced unencrypted user credentials from view and test

[4.19.4]
--------
* feat: removed unencrypted columns of user data credentials in blackboard config ENT 8010

[4.19.3]
--------
* feat: allowing for group members to be specified when fetched

[4.19.2]
--------
* feat: added endpoint for pending_enterprise_customer_admin_user.

[4.19.1]
--------
* fix: Update language for disable_expiry_messaging_for_learner_credit field

[4.19.0]
--------
* feat: Introduce disable_expiry field on the enterprise customer model

[4.18.6]
--------
* feat: allowing for group members to be revived by reassigning

[4.18.5]
--------
* feat: force transmit content metadata if customer configs are modified

[4.18.4]
--------
* fix: only creating membership records for relevant ECUs

[4.18.3]
--------
* fix: indentation error in for loop

[4.18.2]
--------
* fix: update enterprise model lookup in removal email task

[4.18.1]
--------
* chore: debugging log lines

[4.18.0]
--------
* feat: updates tasks usage of create_recipient to create_recipients

[4.17.8]
--------
* fix: adding missing migration file

[4.17.7]
--------
* fix: update group invite and removal notification tasks

[4.17.6]
--------
* fix: allowing for search lookup of group members in django admin

[4.17.5]
--------
* fix: hard deleting expired group memberships

[4.17.4]
--------
* fix: update language cookie if langauge cookie is not same as user's language preference

[4.17.3]
--------
* feat: replacing non encrypted fields of blackboard config model with encypted ones

[4.17.2]
--------
* feat: added fields for holding encrypted data in database for blackboard

[4.17.1]
--------
* revert: revert async task functionality implemented in 4.15.6
* fix: update language cookie for an enterprise learner

[4.17.0]
--------
* feat: limit the number of resulting learners in Django admin manage learners view

[4.16.5]
--------
* feat: splitting out group membership serializer learner id into lms user ID and ecu ID

[4.16.4]
--------
* revert: fix: set default langauge for all learners linked with an enterprise customer

[4.16.3]
--------
* fix: fixing the removal logic for EnterpriseGroupMemberships, adding optional flag

[4.16.2]
---------
* fix: fix the PATCH method of ``EnterpriseCourseEnrollmentView``.

[4.16.1]
---------
* fix: add enterprise audit reporting status in plotly auth token

[4.16.0]
---------
* feat: Adding python3.11 support. Dropped django32 support.

[4.15.12]
---------
* feat: update enterprise customer serializer to include active integration codes

[4.15.11]
---------
* fix: support `force_enrollment` in serializers used by bulk enrollment (ENT-8788)

[4.15.10]
---------
* fix: set default langauge for all learners linked with an enterprise customer

[4.15.9]
--------
* fix: return a 404 response for inactive CSOD customers while fetching courses

[4.15.8]
--------
* fix: SSO self-serve tool invalid entityId parsing

[4.15.7]
--------
* feat: add send group membership invite and removal braze emails

[4.15.6]
--------
* perf: update user preferences inside an async task to void request timeout

[4.15.5]
--------
* fix: Improved the query to only fetch active configs for CSOD customers.

[4.15.4]
--------
* fix: allowing for existing pecus to be added to enterprise groups

[4.15.3]
--------
* feat: replacing non encrypted fields of degreed config model with encrypted ones

[4.15.2]
--------
* feat: save cornerstone learner's information received from frontend.

[4.15.1]
--------
* feat: allowing for sorting and filtering of the enterprise group learner endpoints

[4.15.0]
---------
* feat: Add new languages in enterprise customer admin

[4.14.0]
---------
* Added the ability for enterprise customers to enable One Academy for its learners.

[4.13.14]
---------
* feat: handle Degreed 409 case (mark as active instead of recreating course)

[4.13.13]
---------
* fix: adding additional info to the enterprise group serializer


[4.13.12]
---------
* feat: adding additional info to the enterprise group membership serializer

[4.13.11]
---------
* feat: pass force_enrollment when bulk enrolling learners

[4.13.10]
---------
* fix: remove filter to debug failing transmissions

[4.13.9]
---------
* fix: add missing filter to disable failing transmissions for 24hrs

[4.13.8]
---------
* feat: adding an activated_at value to group membership records

[4.13.7]
---------
* fix: adding get_queryset for fix of integrated channel api logs loading

[4.13.6]
---------
* feat: disable failing transmissions for 24hrs

[4.13.5]
---------
* feat: added autocomplete for enterprise customer in EnterpriseCustomerCatalogAdmin

[4.13.4]
---------
* feat: admin pages for enterprise groups and enterprise group memberships

[4.13.3]
---------
* feat: adding management command to remove expired pending group memberships

[4.13.2]
---------
* feat: add a waffle flag for enterprise groups feature

[4.13.1]
---------
* feat: adding soft delete functionality for groups and group memberships

[4.13.0]
---------
* feat: add Waffle-based `enterprise_features` to the `EnterpriseCustomerUserViewSet`.

[4.12.6]
---------
* fix: Proximus learner transmission failures

[4.12.5]
---------
* feat: adding a group membership to the EnterpriseCustomerUserReadOnlySerializer

[4.12.4]
---------
* feat: adding assign_learners and remove_learners api endpoints for enterprise groups

[4.12.3]
---------
* feat: management command to clear out excessive records for API log table

[4.12.2]
---------
* feat: add api /learners/ endpoint to the enterprise group viewset

[4.12.1]
---------
* feat: unlink canvas user if decommissioned on canvas side

[4.12.0]
---------
* feat: Remove history tables for integrated channels customers configurations.

[4.11.15]
---------
* feat: CRUD api endpoints for the enterprise group table

[4.11.14]
---------
* feat: added channel_name for api call logs records

[4.11.13]
---------
* feat: Update IntegratedChannelAPIRequestLogs list view

[4.11.12]
---------
* feat: new enterprise models relating to enterprise groups

[4.11.11]
---------
* feat: record degreed API calls

[4.11.10]
---------
* feat: add unique constraint on learner data transmission audit models

[4.11.9]
---------
* feat: register admin view for IntegratedChannelAPIRequestLogs

[4.11.8]
---------
* chore: Update requirements

[4.11.7]
---------
* feat: update canvas client to store API calls in DB

[4.11.6]
---------
* feat: Added a flag for prequery search suggestions

[4.11.5]
---------
* fix: Added logs and remove cornerstone from management command

[4.11.4]
---------
* feat: update blackboard client to store API calls in DB

[4.11.3]
---------
* feat: update cornerstone client to store API calls in DB

[4.11.2]
---------
* feat: added caching for fetching degreed course id

[4.11.1]
---------
* Added management command to fix `LearnerDataTransmissionAudit` table records.

[4.11.0]
---------
* Added the ability for enterprise customers to enable/disable academies.

[4.10.11]
---------
* fix: add missing comma to catalog query fields list.

[4.10.10]
---------

feat: remove ability to edit catalog `include_exec_ed_2u_courses`


[4.10.9]
--------

feat: added logs temporarily for ENT-8276

[4.10.8]
--------

fix: guard against null content_filters


[4.10.7]
--------

feat: mgmt command to add exec-ed exclusions to catalogs


[4.10.6]
--------

fix: tweak catalog compare mgmt command


[4.10.5]
--------

fix: tweak catalog compare mgmt command


[4.10.4]
--------

revert: 4.10.1

[4.10.3]
--------

feat: management command to test query migration


[4.10.2]
--------

feat: removed unencrypted user credentials data columns


[4.10.1]
--------

feat: added json field in learner transmission audit to record 3 most latest response statuses

[4.10.0]
--------

feat: enrollment API enhancements

- Allows Enrollment API Admin to see all enrollments.
- Makes the endpoint return more fields, such as: enrollment_track,
  enrollment_date, user_email, course_start and course_end.
- Changes EnterpriseCourseEnrollment's default ordering from 'created'
  to 'id', which equivalent, but faster in some cases (due to the
  existing indes on 'id').

[4.9.5]
--------

feat: replacing non encrypted fields of moodle config model with encrypted ones

[4.9.4]
--------

feat: Add model for integrated channel API request log table (ENT-8018)

[4.9.3]
--------

fix: Remove SAP debug logs

[4.9.2]
--------

refactor: learner data transmission audit record  to utilize the existing records (ENT-8005)

[4.9.1]
--------

fix: enable printing of error messages from the SSO Orchestrator API (ENT-8169)

[4.9.0]
--------

feat: add "Setup Auth org id" action for Enterprise Customers (ENT-8169)

[4.8.18]
--------

feat: added logs to debug ENT-8130

[4.8.17]
--------

fix: remove logs from Degreed2 client

[4.8.16]
--------

fix: removed course completion check from is_already_transmitted utility (ENT 7837)

[4.8.15]
--------

fix: restructured response from moodle request wrapper
feat: replacing non encrypted fields of moodle config model with encrypted ones (ENT 5613)

[4.8.14]
--------

feat: Modified existing content transmission job to post skills metadata to Degreed2

[4.8.13]
--------

fix: fixed create_course_completion request's response handling in case return body is 0

[4.8.12]
--------

* chore: update paragon npm dependency to move to the new @openedx scope.


[4.8.11]
--------
feat: allow incomplete course learner transmissions till completion
refactor: adding log inside moodle request wrapper

[4.8.10]
--------
feat: not submitting sso orchestrator records if no changes occur

[4.8.9]
-------
feat: adding timeouts to sso orchestrator configurations and api cleanup

[4.8.8]
--------
fix: added more logs and handled edge cases in Degreed assign skills job

[4.8.7]
--------
refactor: Override the default save method of ``EnterpriseCustomerPluginConfiguration`` to update only changed fields

[4.8.6]
--------
feat: add marked_authorized flag to SSO config

[4.8.5]
--------
feat: Added a management command to assign skills to Degreed courses

[4.8.4]
--------
fix: changed relative resumeCourseRunUrl to an absolute URL

[4.8.3]
--------
refactor: adding log for learner data transmission

[4.8.1]
--------
feat: integrated resumeCourseRunUrl into enrollments API

[4.7.6]
--------
chore: remove unnecessary logs from the integrated channels

[4.7.5]
--------
feat: added flag to allow in progress course learner data transmission

[4.7.4]
--------
feat: added fields for holding encrypted data in database

[4.7.3]
--------
feat: added management command to re-encrypt enterprise customer reporting configs

[4.7.2]
--------
feat: stop learner data transmissions for course runs

[4.7.1]
--------
chore: retire Degreed v1 code from the set of channels

[4.7.0]
--------
feat: Add an ``api-docs`` page that lives at ``[LMS_ROOT_URL]/enterprise/api-docs/``

[4.6.12]
--------
feat: unlink degreed2 inactive user

[4.6.11]
--------
chore: Aligning SAP naming conventions

[4.6.10]
--------
chore: Update requirements

[4.6.9]
-------
chore: returning SP metadata url from the sso orchestrator to the API caller

[4.6.8]
-------
feat: truncate API Response before writing to the APIResponseRecord
fix: initiate filtering the API Response only when a successful response is received

[4.6.7]
-------
feat: filter courses from API Response of SAPSF to store in the APIResponseRecord table

[4.6.6]
-------
chore: orchestrator exception handling and submission refinements

[4.6.5]
-------
feat: Added logs for Degreed2 client

[4.6.4]
-------
chore: updating sso orchestrator self service api endpoints

[4.6.3]
-------
fix: Remove not required fields

[4.6.2]
-------
fix: clarify contact email helper text for enterprise customer

[4.6.1]
-------
feat: Added the disable_subject_metadata_transmission flag to CornerstoneEnterpriseCustomerConfiguration.

[4.6.0]
-------
feat: Added enable_source_demo_data_for_analytics_and_lpr field to EnterpriseCustomer.

[4.5.7]
-------
fix: Fixed ChatGPT prompt and a few model modifications for better readability for admins.

[4.5.6]
-------
feat: Added logs for learner completion data post request[moodle]

[4.5.5]
-------
chore: sso orchestrator configs should start inactive and be activated upon successful configuration

[4.5.4]
-------
feat: inactive moodle course instead of true delete

[4.5.3]
-------
feat: added dry run mode for content metadata transmission

[4.5.2]
-------
chore: adding a more flexible way of fetching api request data

[4.5.1]
-------
fix: fix how we determine the value of active flag within schedule for SAP

[4.5.0]
-------
feat: Add the ``enable_programs`` field for EnterpriseCustomer

[4.4.0]
-------
feat: Add the ``enable_pathways`` field for EnterpriseCustomer

[4.3.4]
-------
feat: add migrations for Django 4.2

[4.3.3]
-------
chore: adding display name to the sso orchestrator table

[4.3.2]
-------
fix: enterprise sso orchestrator api cleanup

[4.3.1]
-------
chore: use lms_update_or_create_enrollment without feature flag

[4.3.0]
-------
feat: Added the ``enable_career_engagement_network_on_learner_portal`` field for EnterpriseCustomer

[4.2.0]
-------
feat: create generic ``PaginationWithFeatureFlags`` to add a ``features`` property to DRF's default pagination response containing Waffle-based feature flags.
feat: integrate ``PaginationWithFeatureFlags`` with ``EnterpriseCustomerViewSet``.

[4.1.15]
--------
feat: enterprise sso orchestrator api client implementation

[4.1.14]
--------
feat: adding read only field to EnterpriseCustomerCatalogSerializer model

[4.1.13]
--------
feat: adding braze email task to sso orchestration endpoint

[4.1.12]
--------
feat: enterprise sso orchestration record table api implementation

[4.1.11]
--------
fix: adding api credential boolean into django

[4.1.10]
--------
chore: adding more logging to the _sanitize_and_set_item_metadata flow

[4.1.9]
--------
Fixing typos

[4.1.8]
--------
Added support for Django 4.2

[4.1.7]
-------
fix: enterprise api credentials endpoint cleanup.

[4.1.6]
-------
fix: putting api_credentials bool in api response to access in admin portal

[4.1.5]
-------
feat: implementing sso enterprise sso orchestrator config table

[4.1.4]
-------
feat: enterprise API Credentials generation endpoints

[4.1.3]
-------
fix: bringing changelog and version number back in sync (re-release of 4.1.2).

[4.1.2]
-------
feat: implementing sso enterprise sso orchestrator config table

[4.1.1]
-------
feat: Added patch endpoint to update an enterprise customer catalog.

[4.1.0]
-------
feat: Added the ability to get AI generated learner engagement and learner progress summary.

[4.0.18]
--------
fix: enrolled course card grouping behavior for exec-ed courses

[4.0.17]
--------
chore: restoring licensed enrollment table if it does not exist

[4.0.16]
--------
feat: Replace deprecated `django-fernet-fields` with its forked `django-fernet-fields-v2`.

[4.0.15]
--------
fix: make api-record in lms admin read only

[4.0.14]
--------
bug: swapping grades api grade_percent return value type from string to float

[4.0.13]
--------
fix: more flexible default site

[4.0.12]
--------
fix: allow sub directories in moodle base URLs

[4.0.11]
--------
feat: upgrade django-simple-history to 3.1.1

[4.0.10]
--------
chore: fixing import path error in management command

[4.0.9]
-------
feat: customizable management command to generate local enterprise data

[4.0.8]
-------
fix: reorganizing enterprise customer django admin portal

[4.0.7]
--------

feat: add grade value to learner transmission for degreed v2

[4.0.6]
--------
fix: variable name conflicts in monthly_impact_report command

[4.0.5]
--------
feat: incorporate additional attributes to degreed v2

[4.0.4]
--------
feat: remove content transmission audits without a catalog uuid

[4.0.3]
-------
fix: changing sap transmit metadata flow to account for rate limiting

[4.0.2]
-------
fix: removing items to delete dependency on the catalog service

[4.0.1]
--------
chore: upgrade course_enrollment from audit to verified

[4.0.0]
--------
chore: upgrade node from version 16 to version 18

[3.69.1]
--------
fix: content metadata exporter sanitizing content to delete

[3.69.0]
--------
refactor: Replaced the deprecated `NullBooleanField` with `BooleanField(null=True)`

[3.68.1]
--------
fix: pick first object from CourseDetails

[3.68.0]
--------
feat: add more metadata into `EnterpriseCourseEnrollmentView`

[3.67.7]
--------
feat: marking orphaned content audits when catalogs are deleted

[3.67.6]
--------
chore: fixing doc string linter errors

[3.67.5]
--------
chore: better formatting of the enterprise api views

[3.67.4]
--------
feat: add button to update customer modified time

[3.67.3]
--------
feat: adding management command to clear error state

[3.67.2]
--------
fix: fixing name of table used by model fetching method

[3.67.1]
--------
chore: more orphaned content transmission logging

[4.0.0]
-------
feat!: upgraded to Node v18, added .nvmrc and updated workflows.

[3.67.0]
--------
fix: compare lowered input email address to lowered auth user record email address during bulk enrollment.

[3.66.8]
--------
fix: optional x-request-id logging

[3.66.7]
--------
feat: optional x-request-id logging

[3.66.6]
--------
* feat: increase the throttle limit of service users for EnterpriseCustomerViewSet
* Switch from ``edx-sphinx-theme`` to ``sphinx-book-theme`` since the former is
  deprecated

[3.66.5]
--------
chore: set default expiration_date for EnterpriseCustomerInviteKey

[3.66.4]
--------
feat: add more logging in the bulk enrollment flow

[3.66.3]
--------
fix: prevent org_id param addition to exec-ed course home url when auth_org_id is not present

[3.66.2]
--------
chore: unique constraint on transmission audits to prevent duplicates

[3.66.1]
--------
fix: Fixed url encoding issue with org_id in executive education course url

[3.66.0]
--------
feat: Added org_id for executive education courses landing page

[3.65.4]
--------
fix: swapping enterprise unenrolled bool to timestamp and minor code cleanup

[3.65.2]
--------
feat: extending the enterprise fulfillment api serializer to contain more info

[3.65.1]
--------
fix: making sure unenrollment is saved while revoking fulfillment

[3.65.0]
--------
feat: new enterprise endpoint to surface filterable unenrolled subsidized enrollments

[3.64.1]
--------
fix: Reverted course_run_url for Executive Education courses

[3.64.0]
--------
feat: Updated course_run_url for Executive Education courses

[3.63.0]
--------
feat: Hooking enterprise enrollments up to platform signals to write unenrollment records.
      New field `unenrolled` on enterprise enrollments to track enrollment status, defaults to `None`.

[3.62.7]
--------
feat: include obsolete attribute in degreed content transmissions

[3.62.6]
--------
chore: adding better logging to the remove dup audit management command

[3.62.5]
--------
feat: include auth_org_id in enterprise customer api

[3.62.4]
--------
fix: duplicate records reading queryset length then splicing

[3.62.3]
--------
feat: Add idempotent catalog creation endpoint

[3.62.2]
--------
fix: management command fix- reading queryset length in a mysql supported way

[3.62.1]
--------
feat: new management command to remove duplicate transmission audits

[3.62.0]
--------
feat: Add 'auth_org_id' field to EnterpriseCustomer for Auth0 integration

[3.61.16]
---------
feat: Q filtering to enterprise customer basic list

[3.61.15]
---------
feat: Add customer catalog write only viewset

[3.61.14]
---------
fix: Integrated channels metadata exporter now considers failed update audits as existing records

[3.61.13]
---------
feat: expands pagination page size from enterprise catalog query view

[3.61.12]
---------
chore: remove codecov from requirements as it removed from PyPi and is breaking CI when trying to install the package. Pinned ``pip-tools`` and ``tox`` in ``common_constraints.txt`` due to dependency resolution issues with ``click`` and ``filelock``.

[3.61.11]
---------
feat: include owners and longer descriptions for degreed2 content metadata transmissions

[3.61.10]
---------
feat: new tagging orphaned content test for integrated channels

[3.61.9]
--------
feat: Serialize and create a viewset for enterpriseCatalogQuery as readonly

[3.61.8]
--------
feat: added enterprise fulfillment viewset

[3.61.7]
--------
feat: surfacing subsidized enrollment uuid value in the bulk enrollment endpoint

[3.61.6]
--------
feat: Add user_id support to enroll_learners_in_courses endpoint

[3.61.5]
--------
fix: Ensure `EnterpriseCustomerBrandingConfigurationSerializer` returns correct logo URL on stage/production after `settings.DEFAULT_FILE_STORAGE` changed to use `storages.backends.s3boto3.S3Boto3Storage` instead of `storages.backends.s3boto.S3BotoStorage`.

[3.61.4]
--------
fix: improved admin screen for system wide enterprise role assignments

[3.61.3]
--------
chore: cleanup squashed migration files

[3.61.2]
--------
fix: migrating uuid and updating column constraints

[3.61.1]
--------
fix: allowing for uuid column migration to be non-unique

[3.61.0]
--------
feat: enterprise entitlements and subsidy based fulfillment models hierarchy rework

[3.60.21]
---------
feat: django admin bulk action to clear remote_deleted_at on ContentMetadataItemTransmission records

[3.60.20]
---------
fix: changing api client to parse grades api response body

[3.60.19]
---------
fix: applied validations on report delivery_method

[3.60.18]
---------
fix: checking for response attr in http exception handling

[3.60.17]
---------
fix: making backend generated fields read only on django admin

[3.60.16]
---------
fix: adding backoff and retry logic to the grades api client

[3.60.15]
---------
feat: allowing manage learners form enroll learners using exec ed modes

[3.60.14]
---------
feat: adding exec ed course mode to enterprise

[3.60.13]
---------
fix: handle file compression check and test

[3.60.12]
---------
feat: adding last modified timestamp to single LMS config endpoints

[3.60.11]
---------
fix: integrations log TypeErrors

[3.60.10]
---------
fix: making moodle client return value match other channels

[3.60.9]
--------
fix: memoize synced_at datetimes on config record

[3.60.8]
--------
fix: failed content deletes and creates are never retried

[3.60.7]
--------
fix: cleaning up serializer field inheritance

[3.60.6]
--------
fix: password is required when pgp key is provided

[3.60.5]
--------
fix: adding an index for performance, non-blocking syntax

[3.60.4]
--------
fix: add back squashed migrations (fixes devstack provisioning)

[3.60.3]
--------
feat: exec ed content is tagged and distinguishable from edx content

[3.60.2]
--------
fix: sorting error reporting audits by all datetimes at once instead of three separate order bys

[3.60.1]
--------
fix: adding an index for performance, testing syntax for no-lock

[3.60.0]
--------
build: write an updated pylintrc and quiet a noisy logging statement

[3.59.2]
--------
chore: allowing for page size specification in error reporting api

[3.59.1]
--------
fix: cleaning up integrated channels inheritance column types

[3.59.0]
--------
refactor: Removed unused code related to tableau.

[3.58.18]
---------
fix: internal service error fix for enterprise branding

[3.58.17]
---------
fix: fixed a bug that didn't allow admins to create an account or update password

[3.58.16]
---------
fix: fix bug that didn't allow admins to customize branding

[3.58.15]
---------
fix: catch update transmissions that failed and need to be resent

[3.58.14]
---------
feat: Add health check for canvas integrated channels

[3.58.13]
---------
feat: Add in learner and content sync time records to integrated channel configs

[3.58.12]
---------
fix: make integrated channels api response record field readonly in admin view

[3.58.11]
---------
fix: Added model field validation for pgp_encryption_key

[3.58.10]
---------
refactor: update enterprise manual reporting to make it generic

[3.58.9]
--------
fix: Added validation for PGP encryption key entered by the user.

[3.58.8]
--------
feat: integration sync reporting viewset improvements

[3.58.7]
--------
feat: populate friendly_status_message in content and learner metadata api

[3.58.6]
--------
chore: smarter canvas client update course behavior (course deleted)

[3.58.5]
--------
feat: integrated channels customer configs soft delete support

[3.58.4]
--------
chore: fixing api view that included unneeded values

[3.58.3]
--------
feat: transmission audit admin view and api improvements

[3.58.2]
--------
fix: integrated channels not picking up courses to update

[3.58.1]
--------
feat: adding new variables to the learner transmission audit model

[3.58.0]
--------
feat: Add a new endpoint to generate a signed token for plotly analytics.

[3.57.3]
--------
feat: remove debug logging used to investigate missing CSOD deletes

[3.57.2]
--------
feat: Added POST support for catalog query preview

[3.57.1]
--------
fix: improving transmission records by moving response body to new table

[3.57.0]
---------
* feat: adds an EnterpriseCatalogQuery.include_exec_ed_2u_courses field.
  When True for an EnterpriseCatalogQuery record, this field indicates that
  course content with type ``executive-education-2u`` should not be excluded from being associated with that record.
  See related enterprise-catalog PR, which includes an ADR: https://github.com/openedx/enterprise-catalog/pull/507

[3.56.16]
---------
feat: integration sync status self service endpoints

[3.56.15]
---------
feat: tagging exported content records for transmission

[3.56.14]
---------
chore: add plugin_configuration_id to standard integration logging

[3.56.13]
---------
chore: smarter canvas client update course behavior

[3.56.12]
---------
chore: adding http status response code to content record django admin table

[3.56.11]
---------
chore: cleaning up Canvas client url construction

[3.56.10]
---------
fix: adhering to urljoin patterns in integrated channels API views

[3.56.9]
--------
fix: properly truncate payload to resolve missing CSOD deletes

[3.56.8]
--------
feat: add debug logging to investigate missing CSOD deletes

[3.56.7]
--------
feat: add debug logging to investigate missing CSOD deletes

[3.56.6]
--------
feat: expand utility of CSOD deleted_at reset job

[3.56.5]
--------
fix: properly pass SAP client status back to content transmission records

[3.56.4]
--------
fix: open redirect url whitelisting for data sharing consent and change enterprise page

[3.56.3]
--------
fix: replace id with uuid in branding logo file path

[3.56.2]
--------
fix: refactor the way we send cornerstone content metadata deletes

[3.56.1]
--------
fix: accounting for integrated Canvas instances that have no root account Ids.

[3.56.0]
--------
feat: refactor content metadata jobs to save api call status

[3.55.3]
--------
fix: accurately selecting content key values when filtering for existing content metadata transmission audits.

[3.55.2]
--------
fix: integrated channels properly handling customers with multiple catalogs that have overlapping content.

[3.55.1]
--------
fix: properly removing update transmission payloads from SAP transmissions before saving completed records.

[3.55.0]
--------
feat: add `enable_executive_education_2U_fulfillment` to `EnterpriseCustomer`

[3.54.2]
--------
fix: follow-on to cornerstone learner records foreign keys job

[3.54.1]
--------
fix: create cornerstone learner audit records with new foreign keys

[3.54.0]
--------
feat: Remove progress, progress_v2 option from reporting configs and move all v1, v2 to v3.

[3.53.4]
--------
fix: update course run selection logic for SAP content exporter

[3.53.3]
--------
feat: mark Cornerstone session token fields read-only in admin

[3.53.2]
--------
feat: update data sharing consent request language

[3.53.1]
--------
feat: Django Admin tweaks for integrations

[3.53.0]
--------
feat: Added management command for weekly nudge to dormant enterprise learners

[3.52.0]
--------
feat: add `enable_portal_learner_credit_management_screen` to `EnterpriseCustomer`

[3.51.1]
--------
feat: basic integrated channels task concurrency control

[3.51.0]
--------
feat: Added command for monthly impact report for enterprise administrators

[3.50.0]
--------
feat: add `enable_learner_portal_offers` to `EnterpriseCustomer`

[3.49.10]
---------
fix: append backslash to ecommerce url and change `get` to `get_or_create` in `fulfill_pending_course_enrollments`

[3.49.9]
--------
feat: add source query param in data sharing consent url

[3.49.8]
--------
chore: add logs for dsc

[3.49.7]
--------
fix: parsing improvements to incorrect learner completion completed-at dates

[3.49.6]
--------
fix: incorrect learner completion completed-at dates

[3.49.5]
--------
feat: add lms_user_id to serialized admin users

[3.49.4]
--------
feat: add dry-run mode to integrated channels

[3.49.3]
--------
fix: don't transmit schedule data to SAP if start or end date is empty

[3.49.2]
--------
feat: improved channel logging

[3.49.1]
--------
fix: add stricter validation on system wide role assignments

[3.49.0]
--------
fix: Return None for context if a ``SystemWideEnterpriseUserRoleAssignment`` has no enterprise_customer and does not apply to all contexts.
     We'll no longer fall back on granting context based on enterprise membership when there is no explicit context.

[3.48.0]
--------
chore: add migration to remove is_active from role assignment model schema

[3.47.2]
--------
chore: remove is_active field from role assignment model

[3.47.1]
--------
chore: remove data-cleaning management commands. prepare for column-removal migration

[3.47.0]
--------
temp: adding system wide role assignment field and management commands to clean data

[3.46.6]
--------
fix: correctly handle multiple canvas and blackboard oauth configs

[3.46.5]
--------
fix: degreed2 improperly tracking completion status

[3.46.4]
--------
fix: Degreed2 estimated time to complete in hours

[3.46.3]
--------
fix: update logic for parsing course price for SAP

[3.46.2]
--------
fix: Degreed2 estimated time to complete in days

[3.46.1]
--------
feat: admin view improvements

[3.46.0]
--------
fix: modify signature of EmbargoApiClient.redirect_if_blocked
Make this signature match and use the same signature that
``openedx.core.djangoapps.embargo.api.redirect_if_blocked()`` now uses.

[3.44.4]
--------
fix: implement back-off and retry for degreed2
fix: drop tpa_hint param in redirects when no SSO

[3.44.3]
--------
fix: Undoes revert of 3.44.0, while also ensuring that
``SystemWideEnterpriseUserRoleAssignment.get_assignments()`` can handle and respect any null values returned
from ``get_context()``.

[3.44.2]
--------
- feat: configure django admin for degreed2 audit records
- fix: Moodle client should accept treat duplicate course id on create as a success

[3.44.1]
--------
fix: no-op version bump (skipping 3.44.0) to account for a revert:
https://github.com/openedx/edx-enterprise/pull/1534

[3.44.0]
--------
fix: [REVERTED] override get_assignments() so that active enterprise uuids come first.

Overrides the SystemWideEnterpriseUserRoleAssignment.get_assignments() method to return
a list of (role, context) assignments, where the first item in the list corresponds
to the currently active enterprise for the user.

[3.43.1]
---------
chore: replace enterprise customer drop-downs in django admin

[3.43.0]
---------
feat: allow admins to remove learners from org

[3.42.5]
---------
fix: improve guards on fk data backfill job

[3.42.4]
---------
feat: updated logic for completions in integrated channels

[3.42.3]
---------
feat: additional fk data backfill performance improvements

[3.42.2]
---------
feat: speed up fk data backfill

[3.42.1]
---------
feat: use new foreign keys on integrated channels audit models

[3.42.0]
---------
feat: add admin_users to ``EnterpriseCustomerSerializer``

[3.41.13]
---------
fix: remove backfill management command arguments

[3.41.12]
---------
fix: Use enterprise customer uuid coming in request data

[3.41.11]
---------
fix: Add unique_together constraint in SystemWideEnterpriseUserRoleAssignment

[3.41.10]
---------
fix: Add management command to backfill missing audit record foreign keys.

[3.41.9]
---------
fix: Squash SAP Success Factors migrations to remove reference to ``PositiveIntegerField``.

[3.41.8]
---------
fix: Alter `enterprise_course_enrollment_id` field from `PositiveIntegerField` to `IntegerField` in `BlackboardLearnerAssessmentDataTransmissionAudit` and `SapSuccessFactorsLearnerDataTransmissionAudit`. This change
require to run migrations on mysql8.

[3.41.7]
---------
fix: add foreign keys to integrated channels audit models

[3.41.6]
---------
fix: making making degreed token base url optional

[3.41.5]
---------
feat: add missing logging for grades api results in integrated channels exporter

[3.41.4]
---------
feat: added html pages for oauth authorization success/failure

[3.41.3]
---------
fix: allow null completed_timestamp field for integrated channels learner audit models

[3.41.2]
---------
feat: setting customer identity provider config is_valid on first SSO login

[3.41.0]
---------
feat: Allow partial_update on `EnterpriseCustomerViewSet`

[3.40.16]
---------
fix: CSOD Learner Audit Django Admin Timeouts

[3.40.15]
---------
fix: Use correct completions URL for Degreed2

[3.40.14]
---------
fix: CornerstoneLearnerDataTransmissionAudit admin view timeout

[3.40.13]
---------
fix: Degreed2 Missing Learner Data Audit Records

[3.40.12]
---------
fix: Degreed2 Missing Learner Data Audit Records

[3.40.11]
---------
feat: New integrated channels Blackboard api endpoint to fetch global config creds

[3.40.10]
---------
feat: Add drafting functionality to save incorrect fields


[3.40.9]
---------
feat: new integrated channels customer configs list view, new integrated channels config serializer `is_valid` field

[3.40.8]
---------
feat: add enable_browse_and_request field to `EnterpriseCustomer`

[3.40.7]
---------
fix: Broken Canvas oauth authorization url

[3.40.6]
---------
feat: SAPSF content metadata transmission now also sends course schedule

[3.40.5]
---------
feat: adding CornerstoneLearnerDataTransmissionAudit admin view
feat: log if-modified-since + content metadata for CSOD

[3.40.4]
---------
feat: support filtering by a list of user ids for `EnterpriseCustomerUserViewSet`

[3.40.3]
---------
feat: show field show_course_price in SAPSF Django admin form

[3.40.2]
---------
feat: override chunk size default to match channel capability

[3.40.1]
---------
chore: squash migrations for blackboard and sap_success_factor apps.

[3.40.0]
---------
fix: Alter `enterprise_course_enrollment_id` field from `PositiveIntegerField` to `IntegerField` in `BlackboardLearnerAssessmentDataTransmissionAudit` and `SapSuccessFactorsLearnerDataTransmissionAudit`. This change
require to run migrations on mysql8.

[3.39.1]
---------
fix: switching blackboard integrated channels from client based auth credentials to global creds

[3.39.0]
---------
fix: ensure `active` field on EnterpriseCustomerUser objects are set to `False` appropriately
feat: add management command to clean up `active` fields on EnterpriseCustomerUser objects

[3.38.7]
---------
feat: customer configs draft saving that makes all variables optional
feat: feat: Add field for Display name for LMS configs

[3.39.0]
chore: dropped Django22, 30 and 31 support

[3.38.6]
---------
feat: add created to enterprise course enrollment serializer fields

[3.38.5]
---------
fix: update link_learners action to respond with error when payload is empty.

[3.38.4]
---------
fix: bugfix for Cornerstone missing completion records

[3.38.3]
---------
fix: more logging to debug missing completion records

[3.38.2]
---------
fix: Django Admin bugfix

[3.38.1]
---------
feat: New crud viewset for IC degreed2 configurations

[3.38.0]
---------
feat: Adds toggle_universal_link endpoint

[3.37.0]
---------
feat: Dependency upgrades

[3.36.13]
---------
fix: check if instance is an iterable rather than a list in ``EnterpriseCustomerUserReadOnlySerializer``

[3.36.12]
---------
feat: add enterprise role assignments to ``EnterpriseCustomerUserReadOnlySerializer``

[3.36.11]
---------
fix: Integrated channels Degreed2 exporter now handles invalid start/end date in content metadata item

[3.36.10]
---------
fix: add `basic_list` action to ``EnterpriseCustomerInviteKeyViewSet`` to return unpaginated set of invite keys.

[3.36.9]
--------
feat: new oauth state for multi-lms-configuration

[3.36.8]
--------
feat: allow more than 1 lms configuration per lms-kind

[3.36.7]
--------
feat: update `enterprise_customer_invite_key` filter and serializer

[3.36.6]
--------
feat: Show OAuth Auth link for Blackboard Admin

[3.36.5]
--------
fix: add support for an ``enterprise_customer_invite_key`` UUID query parameter to be passed and handled by the ``EnterpriseProxyLoginView``

[3.36.4]
--------
feat: OAuth Auth link for Blackboard Admin

[3.36.3]
--------
feat: Integrated channels, grade send logic only logs instead of raising when enterprise_customer_user record is inactive

[3.36.2]
--------
feat: add is_active on enterprise customer invite key

[3.36.1]
--------
feat: improved integrated channel log consistency

[3.36.0]
--------
feat: added view to link learners from a enterprise customer key

[3.35.3]
--------
fix: require expiry date on ``EnterpriseCustomerInviteKey`` model

[3.35.2]
--------
feat: reformat integrated channels logging to be more splunk friendly

[3.35.1]
--------
docs: Updating help_text for universal_link field on EnterpriseCustomer model

[3.35.0]
--------
feat: Adding universal_link field to EnterpriseCustomer model

[3.34.2]
--------
feat: add try catch block to skip unfound courses

[3.34.1]
--------
feat: add enterprise customer invite key model and viewset

[3.34.0]
--------
feat: New management command to revert enrollment data

[3.33.12]
---------
feat: SAPSF integrated no longer considers grade change as a reason to retransmit completions.

[3.33.11]
---------
feat: New management command to backfill end dates on Canvas

[3.33.10]
---------
fix: incorrectly skipping completion transmissions

[3.33.9]
---------
feat: allow filtering enterprise learners by enterprise uuid and enterprise role

[3.33.8]
---------
fix: Moodle duplicate content metadata records detected

[3.33.7]
---------
fix: allow for records to be saved for integrated channels' content across catalogs

[3.33.6]
---------
fix: CSOD API session tokens bugfix

[3.33.5]
---------
fix: CSOD API session tokens are now saved to the customer's configuration instead of individual transmission audits

[3.33.4]
---------
feat: integrated channels only requests content metadata for courses that need updating

[3.33.3]
---------
feat: Change Bulk Enrollment Assignment Logic for Pending learners

[3.33.2]
---------
fix: no longer notify learners of already existing enrollments

[3.33.1]
---------
fix: Rename model field from key to client_id: Degreed2

[3.33.0]
---------
feat: New Integrated channel Degreed v2.

[3.32.0]
---------
feat: Added management command to fix DSC records having spaces instead of +.

[3.31.1]
---------
fix: pip-tools upgrade

[3.31.0]
---------
feat: new integrated channels content metadata transmitter flow

[3.30.14]
---------
fix: blackboard logging function was not returning desired string

[3.30.13]
---------
fix: properly weight blackboard grades

[3.30.12]
---------
* chore: update course enrollments through lms

[3.30.11]
---------
* docs: added adr for zero state browsing with universal link

[3.30.10]
---------
* fix: refactor moodle _post to use body params

[3.30.9]
---------
* chore: Don't expire courses that have been modified after given date

[3.30.8]
---------
* feat: Added a boolean in EnterpriseCustomer to specify whether labor market data should be available in learner portal

[3.30.7]
---------
* update admin banner notification text field with following changes
* increase max_length from 255 to 512
* update help text
* use textarea widget in django admin

[3.30.6]
--------
* maint: Integrated channels detection system of catalog changes needed is now disabled via override.

[3.30.5]
--------
* fix: Integrated channels data transforming generates json serializable fields.

[3.30.4]
--------
* fix: Blackboard integrated channel now correctly synchronizes the one-and-only valid refresh_token

[3.30.3]
--------
* fix: content_filter in django admin was broken after the jsonfield upgrade, so this contains fix for that

[3.30.2]
--------
* fix: switch is_revoked to True on LicensedEnterpriseCourseEnrollment after license expiration

[3.30.1]
--------
* Allowing management commands to optionally run on inactive Integrated Channel configurations

[3.30.0]
---------
* Switched back to ``jsonfield`` from ``jsonfield2``

[3.29.0]
---------
* Added api for fetching field choices from EnterpriseCustomerReportingConfiguration

[3.28.24]
---------
* Integrated channels Canvas: now fills in Start/end dates in description, and uses Course participation type

[3.28.23]
---------
* Fix cornerstone character limit bug with dict database table

[3.28.22]
---------
* fix: Adding error handling for role assignment backfill management command

[3.28.21]
---------
* bug: The exporter now properly handles instances when enterprise customer catalogs do no need updates.

[3.28.20]
---------
* feat: Added enterprise_learner role assignment backfill management command

[3.28.19]
---------
* fix: additional Moodle field changes

[3.28.18]
---------
* Added customer config based learner data transmission feature flag

[3.28.17]
---------
* Improve error logging in the Moodle integration

[3.28.16]
---------
* Fix import error used by bulk enrollment in utils

[3.28.15]
---------
* integrated channels: single learner assessment exporter logging is not helpful right now so improve it.

[3.28.14]
---------
* logging improvement when calling integrated channels extract_integration_id

[3.28.13]
---------
* fixes the way moodle queries for courses ENT-4806

[3.28.12]
---------
* Integrated channels automatically fill in current date for audit completions if date not available.

[3.28.11]
---------
* Create "enterprise_learner" role when ``EnterpriseCustomerUser`` records are re-linked.
* When ``EnterpriseCustomerUser`` records get deleted, also delete the "enterprise_admin" role specific to the relevant enterprise customer.

[3.28.10]
---------
* Integrated channel transmitter completions routine now logs as error, any status codes greater than or equal to 400

[3.28.9]
---------
* Include a ``failure_reason=dsc_denied`` to the DSC failure url when learner denies the DSC terms.

[3.28.8]
---------
* SAP integrated channel django form gets missing idp id field

[3.28.7]
---------
* Degreed integrated channel now uses idp_id explicitly when calling get_remote_id()

[3.28.6]
---------
* SAP integrated channel now uses idp_id explicitly when calling get_remote_id()

[3.28.5]
---------
* Fixed datetime issue in email_drip_for_missing_dsc_records.

[3.28.4]
---------
* Integrated channels: audit track completion status now based on incomplete non-gated content

[3.28.3]
---------
* Integrated channels: log response code and message if SAP post fails

[3.28.2]
---------
* Add `progress_v3` report type for enterprise reporting.

[3.28.1]
---------
* Inject a failure reason into the ``failure_url`` query params when a verified course mode
  is not available for DSC-based enrollments.

[3.28.0]
---------
* Added support for Django 3.0, 3.1 and 3.2

[3.27.27]
---------
* Adds enterprise catalog query title as an optional attribute to create/update post requests on the catalog service.

[3.27.26]
---------
* Refactor data-sharing consent GET and POST handlers to not have too many statements,
  because readability matters.

[3.27.25]
---------
* Blackboard Integrated channel oauth2 refresh token handling fixes.

[3.27.24]
---------
* Adding a new EnterpriseEnrollmentSource to be used for bulk enrollment.

[3.27.23]
---------
* Add logging of user id for troubleshooting in a couple of locations.
* Clean up pylint suppressions and rules using latest rules set by edx-lint.

[3.27.22]
---------
* Prevent failures on integrated channels delete requests when courses are not found.

[3.27.21]
---------
* Encode invalid course keys for CSOD customers

[3.27.20]
---------
* Handle content_last_modified not provided by enterprise catalog

[3.27.19]
---------
* Localize timezones on catalog modified min (not found) values

[3.27.18]
---------
* Integrated channels util functions needed to base64 urlsafe encode/decode course keys for use with some LMS systems like Cornerstone.

[3.27.17]
---------
* Integrated channels now checks and uses catalog modified times to determine if an update is needed before retrieving content metadata.

[3.27.16]
---------
* Making bulk catalog query ID update params optional

[3.27.15]
---------
* Added title field in ``AdminNotification`` table.

[3.27.14]
---------
* Adding the ability to specify parameters in the bulk catalog query ID updated management command.

[3.27.13]
---------
* Revert 'Start my course' links in bulk enrollment emails to courseware based links instead of learner portal.

[3.27.12]
---------
* Prevent django admin deletions of catalog queries. Added management command to bulk update catalogs of their query IDs

[3.27.11]
---------
* Avoid failure when an email send in the learners loop fails, for notify_enrolled_learners

[3.27.10]
---------
* Use celery tasks for emails sent using EnterpriseCustomer's notify_enrolled_learners method

[3.27.9]
--------
* Fix SAP Course Completion payload format again.

[3.27.8]
--------
* Fix SAP Course Completion payload format.

[3.27.7]
--------
* Replace EnrollmentApiClient calls from Bulk enrollment with a newly minted python api call (non-REST) from edx-platform

[3.27.6]
--------
* Filter available IDPs for Enterprise Customers by new boolean flag on ProviderConfig model.

[3.27.5]
--------
* Removing CSOD Integrated Channel from the list of supported channels for the content metadata transmission task.

[3.27.4]
--------
* Add pagination handling to integrated channels Blackboard client

[3.27.3]
--------
* Adds flag to SAP Success Factors customer configuration to switch SAP endpoints for learner completion calls.

[3.27.2]
--------
* Ensure deletion and unlinking of a ``EnterpriseCustomerUser`` record only deletes the ``enterprise_learner`` system-wide role for that
  particular ``EnterpriseCustomerUser``, as opposed to all ``enterprise_learner`` roles associated with the user.

[3.27.1]
--------
* Updates bulk enrollment email template.

[3.27.0]
--------
* Added enterprise uuid support in course enrollment.  ERTE-5

[3.26.23]
---------
* Fix the way that ``page_size`` is passed as a param to the ``get_content_metadata`` endpoint.
  Add a unit test for the ``EnterpriseCatalogApiClient.get_content_metadata()`` method, which
  was previously untested.

[3.26.22]
---------
* Set the EnterpriseCatalogApiClient get_content_metadata request page_size parameter to 50; the enterprise-catalog
  service has a default page_size of 10.  This change means that we'll make a smaller overall number of SELECTs
  against the enterprise-catalog database.

[3.26.21]
---------
* Adds error handling and logging to the assignment deduplication management command.

[3.26.20]
---------
* Updates requirements and style changes to match the latest Pylint.

[3.26.19]
---------
* Updates to integrated channels catalogs to transmit help text.

[3.26.18]
---------
* Overriding default chunk size for SAP and Canvas integrations.

[3.26.17]
---------
* Adds Segment tracking for bulk enrollment method.

[3.26.16]
---------
* Added history tables for EnterpriseCustomerUser and SystemWideEnterpriseUserRoleAssignment.

[3.26.15]
---------
* Added management command to clean up duplicate transmitted assignments for the integrated channels.

[3.26.14]
---------
* Fixed issue with API version in Tableau client.

[3.26.13]
---------
* Fixed issue with CourseEnrollment receiver when learner has multiple enterprises.

[3.26.12]
---------
* Canvas integrated channel now supports create_or_update pattern for courses. Detects/logs deleted courses.

[3.26.11]
---------
* Removed ``ENABLE_MULTIPLE_USER_ENTERPRISES_FEATURE`` waffle switch

[3.26.10]
---------
* Fix forward for parameter rename changing the signals API in 3.26.7

[3.26.9]
--------
* Added support to use default idp in Enterprise slug login if there are multiple.

[3.26.8]
--------
* added support for redirecting user to default IDP, in case multiple IDPs's attached

[3.26.7]
--------
* developer-only facing updates to standardize LMS Integrated Channels logging.

[3.26.6]
--------
* added an update api call to assign tableau user roles

[3.26.5]
--------
* fix: Bypass slumber's getattr definition when requesting enrollments for usernames starting with '_'
  (because slumber will raise an AttributeError from getattr when requesting a resource that starts with '_').

[3.26.4]
--------
* removed unnecessary call to ecom in bulk enrollment (process of assigning a license already accounts for this)

[3.26.3]
--------
* added --skip-unlink param in unlink_enterprise_customer_learners command to just remove DSC records.

[3.26.2]
---------
* Added logs for enterprise users created in tableau.

[3.26.1]
--------
* Added check to configure reports only for Catalog over SFTP.

[3.26.0]
---------
* Added support for admin scheduled banners that run from date x to date y.

[3.25.2]
--------
* Log exception stack trace during DSC licensed-enrollment flow, so that
  we can look at log messages and understand what exactly is failing.

[3.25.1]
--------
* bug fix, properly handle API response pagination from Canvas.

[3.25.0]
--------
* added management command to unlink learners from their enterprise and
  deleting DSC and EnterpriseCourseEnrolment records.

[3.24.0]
--------
* added ``enable_compression`` flag in EnterpriseCustomerReportConfiguration table.

[3.23.12]
---------
* Database based template system for enrollment emails, including support for Admin and Self enroll modes.
  Admin mode for Bulk enrollment, existing enrollment emails still use the current template.

[3.23.11]
---------
* Log more specific information about HTTP client errors that are caught when using the LMS
  enrollment API.  Also send an exception event to the monitoring service when this happens, even
  though we handle the exception "gracefully".

[3.23.10]
---------
* Send long dsc url in missing DSC email as individual params.

[3.23.9]
---------
* Reduced the DSC url size to account for character limit in Segment event properties.

[3.23.8]
---------
* Remove hardcoded admin permission constraints for ContentMetadataItemTransmission integrated channel model.

[3.23.7]
---------
* Canvas integrated channel now 'concludes' course when sending deletion event, instead of 'delete'.

[3.23.6]
---------
* Optimized handling of conditions defining the absence of a DSC.

[3.23.5]
---------
* Added exception handling in consent missing email.

[3.23.4]
---------
* Added a check for enterprise DSC configuration in missing DSC drip.

[3.23.3]
---------
* Added a check for course access before sending Segment event for missing DSC.

[3.23.2]
---------
* Added new field reply_to in enterprise customer where learner's reply to enterprise emails will be delivered.

* Removed migrations that have been merged into squashed migrations.

[3.23.1]
---------
* Fix: filter out EnterpriseCourseEnrollments without corresponding CourseEnrollment records in learner portal view.

[3.23.0]
---------
* Added support for ``--enrollment-before`` and ``--no-commit`` params in ``email_drip_for_missing_dsc_records`` command.

[3.22.16]
---------
* Fixed Segment json string issue for DSC email drip

[3.22.15]
---------
* Added additional Segment event properties for missing DSC drip email

[3.22.14]
---------
* Fixed timezone issue in comparison of course start datetime

[3.22.13]
---------
* Make enterprise customer uuid mandatory for `TableauAuthView`

[3.22.12]
---------
* Change the verbose name and help text for the ``enable_integrated_customer_learner_portal_search`` field on the ``EnterpriseCustomer`` model.

[3.22.11]
---------
* No longer call into the removed email_marketing platform djangoapp

[3.22.10]
---------
* Use Braze for sending data sharing consent drop emails, add the DSC link inside the drip email.

[3.22.9]
--------
* Expose enterprise catalog uuids associated with an Enterprise Customer in the ``enterprise-customer`` API endpoint.

[3.22.8]
--------
* Add dashboard admin rbac role permission on tableau auth view so that only
  enterprise dashboard admins can access this view.
* Add support to generate tableau auth token based on incoming enterprise customer's uuid

[3.22.7]
--------
* chore: upgrade edx-enterprise requirements

[3.22.6]
--------
* Improves performance of enterprise role assignment admin page
* Deletes custom get_search_results() method, since ``enterprise_customer__name`` is now a viable search field
* Improves pagination by asking for an estimated row count from Mysql ``INFORMATION_SCHEMA.TABLES``
* Turns 1 + N query into 1 query via proper use of ``list_select_related``

[3.22.5]
--------
* Fix: no longer stringifying `None` values passed to enterprise catalog creations calls

[3.22.4]
--------
* Fix: learner_data exporter bug fix and refactor for cleaner enrollment filtering

[3.22.3]
--------
* Feature: including EnterpriseCatalogQuery UUID field in request payload to enterprise-catalog on EnterpriseCatalog updates

[3.22.2]
--------
* Feature: new UUID field on EnterpriseCatalogQuery model (and update to all existing query objects)

[3.22.1]
--------
* Refactor: integrated channels learner exporter replace course api client

[3.22.0]
--------
* Added a management command to send emails to learners with missing DSC

[3.21.4]
--------
* allow searching of enterprise customer records with hyphenated uuid
* add typeahead search dropdown to improve enterprise customer search on
  enterprise reporting configuration

[3.21.3]
--------
* When a learner is linked from manage learners page, in-activate learner's other enterprises

[3.21.2]
--------
* Added support of multiple identity_providers in enterprise.models.get_remote_id.

[3.21.1]
--------
* Added multiple identity_providers in EnterpriseCustomerApi

[3.21.0]
--------
* Added the ability to link/unlink enterprise customer catalogs with enterprise reporting configuration via its API endpoint.

[3.20.5]
--------
* Integrated channels learner_data module refactored to avoid making some LMS REST API calls

[3.20.4]
--------
* Refactored code in `proxied_get()` to clean up duplicate logic.

[3.20.3]
--------

* Removing unused and out of date endpoints for Bulk Enrollment

[3.20.2]
--------
* Allow licensed audit enrollment to have a path to upgrade into verified

[3.20.1]
--------
* update edx-rbac to 1.4.2, plus a bunch of other version bumps.

[3.20.0]
--------
* feat: add support for enterprise admins to create pending enterprise users

[3.19.0]
--------
* feat: add support for creating multiple pending enterprise users

[3.18.7]
--------

* Refactored bulk enrollment serializer and bug fixes to the bulk enrollment endpoint.

[3.18.6]
--------

* fix: The update_role_assignments_with_customers command no longer updates records.  It only creates
  new records, which helps de-risk the operation.

[3.18.5]
--------
* fix: do not include unpublished courses when enrollment link resolves course_runs

[3.18.4]
--------

* fix: The update_role_assignments_with_customers command no longer deletes open assignments.  Allowing it to do so
  left us prone to error when an explicit enterprise_customer_uuid arg is provided.  We should modify this command
  in the future to perform deletions of open assignments as its only action, and it should only be invoked this way
  after we have verified that all backfilled enterprise_customer fields on the assignments have been set correctly.

[3.18.3]
--------

* Adds the catalog admin role to ``roles_api.roles_by_name()``.

[3.18.2]
--------

* Removes course mode as a required parameter to the bulk subscription enrollment endpoint.

[3.18.1]
--------

* Adds bulk enterprise learner in bulk courses enrollment endpoint with pending user support.

[3.18.0]
--------

* Adds a management command to update all ``SystemWideEnterpriseUserRoleAssignment`` records in a way
  that makes them more explicitly defined.

[3.17.47]
---------

* Bug fix to remove a deprecated parameter that was causing bulk enrollments to fail.

[3.17.46]
---------

* Made help text of sender_alias more generic.

[3.17.45]
---------

* Fix bulk enrollment endpoint to process email_csv and email as well

[3.17.44]
---------

* Replaced an LMS Enrollment API call with direct call the DB to avoid LMS rate limiting during integrated channels bulk jobs.

[3.17.43]
---------

* Updated the default IDP priority of enterprises for social auth.

[3.17.42]
---------

* Change canvas_course_id to BigInteger: Integrated Channels

[3.17.41]
---------

* Upgrade django-ipware to version 3.0.2

[3.17.40]
---------

* Read CSV files using `utf-8-sig` encoding to handle Byte Order Mark

[3.17.39]
---------

* Rename `Owners` field to `Partners` for Cornerstone Integration

[3.17.38]

* Omitting assessment level reporting from integrated Canvas learners final grade to not have redundant reported points
  between final grades and subsection grades.

[3.17.37]
---------

* Refactor to only create an ``EnterpriseCourseEnrollment`` if we successfully create/update a ``CourseEnrollment`` record

[3.17.36]
---------

* Properly filtering integrated channels that support assessment level reporting.

[3.17.35]
---------

* Map "estimated_hours" to "credit_hours" in addition to "total_hours" in SAP.

[3.17.34]
---------

* Removing temporary logs from integrated channels.

[3.17.33]
---------

* Enable manually adding learners to multiple enterprises

[3.17.32]
---------

* Adding the logic to select default provider in case an enterprise has multiple identity providers attached.

[3.17.31]
---------

* Change moodle course title in exporter, to include edX text.

[3.17.30]
---------

* Investigatory logging to track down Integrated Channels transmission issues.

[3.17.29]
---------

* Prevent NoneType string concatenation when handling multiple enterprises logistration without redirects.

[3.17.28]
---------

* Adds default field in enterprise customer identity provider table to select default IDP if there are more than one
  IDPs attached with enterprise.

[3.17.27]
---------

* Adding Logging to single learner assessment level reporting task.

[3.17.26]
---------

* Updating docs to reflect method behaviors.

[3.17.25]
---------

* Making failed SAP user remote ID retrievals log relevant context data.

[3.17.24]
---------

* Making sure Canvas Integrated Channel properly url encodes user identifier fields.

[3.17.23]
---------

* Fixing assessment level reporting audit retrieval.

[3.17.22]
---------

* Adds content metadata item transmission table to Django Admin.

[3.17.21]
---------

* Introduce and use a ``roles_api`` module and use the roles API in signal receivers
  that need to create or delete role assignments.
* For created or updated learner and admin enterprise users, associate their user-role
  with the ``enterprise_customer`` to which that user is linked.
* Install django-cache-memoize.

[3.17.20]
---------

* Adds better exception handling to the SAP integrated channels.
* Adds better logging to the base transmission process in the integrated channels.

[3.17.19]
---------

* Removes the sync_enterprise_catalog_query boolean field from the EnterpriseCustomerCatalog model.
* Adds migration to remove the sync_enterprise_catalog_query boolean field.

[3.17.18]
---------

* Removes all references to the sync_enterprise_catalog_query boolean field from the EnterpriseCustomerCatalog model.
* Updates all conditional use of the sync_enterprise_catalog_query field to be True.
* A second PR will follow to remove the model field and perform the db migration (blue/green deployment safe).

[3.17.17]
---------

* Added a catch all exception block to ensure login flow is not interrupted by analytics user sync.

[3.17.16]
---------

* Include course mode for the user's ``student.CourseEnrollment`` in the ``EnterpriseCourseEnrollmentSerializer``.

[3.17.15]
---------

* In ``SystemWideEnterpriseUserRoleAssignment``, Use either ``applies_to_all_contexts`` or ``enterprise_customer``
  if they are True or non-null, respectively, in determining the result of ``get_context()``,
  but continue to return list of all linked enterprise customer UUIDs if not, (which is the current behavior).
  This is a small step on our journey to explicitly defining user-role assignments.

[3.17.14]
---------

* On the ``SystemWideEnterpriseUserRoleAssignment`` model, adds an ``enterprise_customer`` FK (nullable)
  and an ``applies_to_all`` boolean field (defaults to False) that indicates if the user has wildcard permissions.
* Updates the admin to show the "effective" customer in the detail view, and the explicit value in the list view.
  The effective value is the deprecated way we currently determine role assignment -
  by implicitly assigning the role on every customer to which the user is linked.
* In the detail view/form, the "Enterprise customer" dropdown contains only customers
  to which the user is currently linked.

[3.17.13]
---------

* added check to make sure enterprise user can only use linked IdP with their enterprise customer.

[3.17.12]
---------

* Conditionally allows the deletion of individual ``EnterpriseCourseEnrollment`` and related
  ``LicensedEnterpriseCourseEnrollment`` records via the Django Admin site, so that site admins can manually
  delete enterprise enrollments that were created in error.
  This is only allowed if a Django settings feature flag is set to ``True``.

[3.17.11]
---------

* Apply edx-rbac migration to add ``applies_to_all_contexts`` field to ``SystemWideEnterpriseUserRoleAssignment``.
* Added endpoints for Cornerstone integrated channel.

[3.17.10]
---------

* added home page logo for EnterpriseSelectionView and EnterpriseLoginView

[3.17.9]
--------

* Fix deprecation warning: ``third_party_auth`` should be imported as ``common.djangoapps.third_party_auth``.

[3.17.8]
--------

* Added new API endpoints for Degreed integrated channel.

[3.17.7]
--------

* Added new field ``sender_alias`` in enterprise customer which will be used in emails except of default alias.

[3.17.6]
--------

* Non-effectual code cleanup / refactor to remove some final pieces of duplication (canvas, blackboard).

[3.17.5]
--------

* Ensure enterprise course enrollments return valid course run statuses such that when a learner earns a passing certificate, the ``enterprise_course_enrollments`` API endpoint deems the course is complete even though the course itself may not have ended yet per the configured dates.

[3.17.4]
--------

* Add some info to the ``EnterpriseCourseEnrollment`` docstring, add ``is_active`` property to same.

[3.17.3]
--------

* Fixed unnecessary integrated channel signal transmission on course completion to inactive customers by adding guard condition.

[3.17.2]
--------

* Stop listening for ``student.CourseEnrollment`` unenrollment signal, as introduced in 3.17.0

[3.17.1]
--------

* Add management command to process expired subscriptions and field on subscriptions to persist that the subscription expiration has been processed

[3.17.0]
--------

* Listen for ``student.CourseEnrollment`` unenrollment signal and delete associated
  ``EnterpriseCourseEnrollment`` record if one exists (we will have a historical record of the deletion).

[3.16.11]
---------

* Retrieve ``EnterpriseCustomerUser`` by both user_id and enterprise_customer to handle users who are pending for more than 1 enterprise.

[3.16.10]
---------

* Forcing embedded enrollment links within integrated Blackboard courses to open new windows to avoid security alert
  prompt.

[3.16.9]
--------

* Upgrade celery to 5.0.4

[3.16.8]
--------

* Added ClientError exception handling for SAPSuccessFactorsAPIClient.

[3.16.7]
--------

* Modify the learner portal enterprise_course_enrollments endpoint to include an ``is_enrollment_active``
  key that indicates the status of the enterprise enrollment's related ``student.CourseEnrollment`.
  Allow the endpoint to optionally accept an ``?is_active`` query param, so that clients may request
  only active enrollments from it.

[3.16.6]
--------

* Improved error handling for SAP Success Factors OAuth2 response.

[3.16.5]
--------

* Refactoring title content metadata in integrated course creation within the Blackboard integrated channel.

[3.16.4]
--------

* Add SuccessFactors Customer Configuration API endpoint.

[3.16.3]
--------

* Update unique constraints for pending Enterprise learners/admins to support users who may be pending for more than 1 Enterprise.
* Fix ``handle_user_post_save`` to account for the potential of being a pending learner/admin for more than 1 Enterprise.

[3.16.2]
--------

* Refactor ``handle_user_post_save`` to be responsible for linking PendingEnterpriseCustomerUser records and granting admin permissions.

[3.16.1]
--------

* Adding backend support for admin portal Blackboard configuration.

[3.16.0]
--------

* Added the ability to enable multiple Identity Providers for a single enterprise customer.

[3.15.0]
--------

* Converted relation between enterprise customer and identity provider to a one-to-many.

[3.14.1]
--------
* Adds new API for Canvas LMS configurations.

[3.14.0]
--------

* Rebranding update: Change fonts and colors, change mobile layout

[3.13.12]
---------

* Adding decorators to missed integrated channel tasks.

[3.13.11]
---------

* Add new API for external LMS configurations.

[3.13.10]
---------

* Use logo from ``get_platform_logo_url`` in the legacy Django templates

[3.13.9]
--------

* Adding Blackboard support for assessment level reporting in the integrated channels.

[3.13.8]
--------

* Bug fix with course key lookup in the Canvas assessment level grade reporting flow.

[3.13.7]
--------

* Rebranding update: move to more robust ``get_platform_logo_url`` and update default branding colors.

[3.13.6]
--------

* Add log for enterprise enrollment page.

[3.13.5]
--------

* Fixed deprecation warnings related with drf methods (detail_route, list_route).

[3.13.4]
--------

* Empty sequence bugfix in catalog api.

[3.13.3]
--------

* Course end date bugfix.

[3.13.2]
--------

* Add course end date to course level metadata.

[3.13.1]
--------

* Base implementation of assessment level reporting for Integrated Channels.

[3.13.0]
--------

* Use full paths for edx-platform/common/djangoapps imports, as described in
  `edx-platform ADR #7 <https://github.com/openedx/edx-platform/blob/master/docs/decisions/0007-sys-path-modification-removal.rst>`_.

[3.12.4]
--------

* Fix silent exception in catalog api call.

[3.12.3]
--------

* Add code_owner custom attribute for celery tasks.

[3.12.2]
--------

* Refresh catalog metadata on create and update

[3.12.1]
--------

* added support for grade, completion and course_structure type reports in enterprise report configurations. Added validation to allow these reports for Pearson enterprises only.

[3.12.0]
--------

* Support uploading a ``course_id`` column in the "Manage Learners" CSV bulk upload to allow manual enrollments in multiple courses at once.

[3.11.1]
--------

* Fixes the issue where user preference value can not be null.

[3.11.0]
--------

* Added spanish translations for data sharing consent page.

[3.10.5]
--------

* Update Moodle integration to single transmission to handle responses properly.

[3.10.4]
--------

* Remove hyphens from  enterprise_customer_uuid for admin user creation and tableau authentication.

[3.10.3]
--------

* Fix timeout on update.

[3.10.2]
--------

* Updated the logic to clear enterprise learner language in a way that db lock does not happen.

[3.10.1]
--------

* change username with enterprise_customer_uuid for tableau trusted authentication and tableau user creation.

[3.10.0]
--------

* Tests only: upgrade to pytest 6+ and factoryboy 3+ to bring up to date with edx-platform.

[3.9.13]
--------

* Adding Blackboard customization to integrated channel content metadata creation.

[3.9.12]
--------

* change username with user_id for tableau trusted authentication and tableau user creation.

[3.9.11]
--------

* add logs to know if data sharing consent is failing because catalog does not contain the course

[3.9.10]
--------

* added POST enterprise-customer/<uuid>/enterprise_learner endpoint to mimic Manage Learners admin form functionality

[3.9.9]
--------

* upgrade version to create new release on pypi.


[3.9.8]
--------

* added error_codes in the logging/error messages for the CourseEnrollmentView for better debugging capability.

[3.9.7]
--------

* Unset learners language so that default_language from enterprise customer may take effect.

[3.9.6]
--------

* Fix DSC tests to verify enrolling a learner with a license_uuid

[3.9.5]
--------

* ENT-2450: Add action to kick off jobs to refresh enterprise catalogs so changes will be immediately visible

[3.9.4]
--------

* Style/UX changes for Moodle integration.

[3.9.3]
--------

* Adding integrated course customization for Blackboard courses.

[3.9.2]
--------

* Re-add check for license uuid when enrolling learners into a course

[3.9.1]
--------

* Added the EnterpriseAnalyticsUser model and tableau integration functions.

[3.9.0]
--------

* Enable enterprise to have a default language configuration for its learners.

[3.8.43]
--------

* ENT-3557: Improve blackboard view logging to better report root cause of auth failure.

[3.8.42]
--------

* ENT-3460: Adding properties to safely use branding config.

[3.8.41]
--------

* Embedded enterprise in the username was removed for tableau trusted authentication.


[3.8.40]
--------

* Bug fix: SAML stripping for unlinking was not properly removing saml prefix.

[3.8.39]
--------

* Blackboard client update/delete and unit tests.

[3.8.38]
--------

* Reverting changes to EnterpriseCustomerBrandingConfig.

[3.8.37]
--------

* Using python properties for EnterpriseCustomerBrandingConfiguration colors.

[3.8.36]
--------

* Authenticate user with Tableau.

[3.8.35]
--------

* Add default branding config object to the Customer record if null.

[3.8.34]
--------

* Implementing Blackboard completion data transmission.

[3.8.33]
--------

* During license revocation, if no audit track exists for the course, attempt to unenroll the learner from it.

[3.8.32]
--------

* Catches/Handles error occurring with Moodle integrated channel.

[3.8.31]
--------

* Refactors the revoke endpoint into smaller parts, so that implementing new logic is easier to manage.

[3.8.30]
--------

* Moodle client bug fix

[3.8.29]
--------

* Make email field optional for sftp delivery for enterprise reporting config

[3.8.28]
--------

* Blackboard exporter

[3.8.27]
--------

* Update ``get_service_usernames()`` to read from a list variable (that may not exist).

[3.8.26]
--------

* Moodle completion data implementation

[3.8.25]
--------

* Blackboard client Oauth2 implementation

[3.8.24] 2020-10-02
-------------------

* Allow learners to enroll with their license in courses when DSC is disabled.

[3.8.23] 2020-10-01
-------------------

* Added Audit grade for Audit mode enrollments in integrated channels.

[3.8.22]
--------

* Updated seed_enterprise_devstack_data to enable the test customer's subscription management screen

[3.8.21] 2020-09-28
-------------------

* Add functionality to save logo file at only one location when saving EnterpriseCustomerBrandingConfiguration instance

[3.8.20] 2020-09-24
-------------------

* Better exception handling for integrated channels.

[3.8.19] 2020-09-24
-------------------

* Copy test from edx-platform over to enterprise to test migrations early.

[3.8.18] 2020-09-23
-------------------

* Initial setup for Blackboard Integrated Channel.

[3.8.17] 2020-09-23
-------------------

* Update logo name and path after the instance is saved to replace None with instance id.

[3.8.16] 2020-09-22
-------------------

* Token expiration handling in canvas client.

[3.8.15] 2020-09-22
-------------------

* Update Data Sharing Consent language.

[3.8.14] 2020-09-21
-------------------

* Add Moodle integration to integrated_channels.

[3.8.13] 2020-09-20
-------------------

* Fix issue with canvas channel not finding a course, by using search endpoint

[3.8.12] 2020-09-21
-------------------

* Fix column width issue for DSC and other pages

[3.8.11] 2020-09-18
-------------------

* Upgrading celery version to 4.4.7 for python 3.8 support

[3.8.10] 2020-09-17
-------------------

* Reverting PR #952.

[3.8.9] 2020-09-16
-------------------

* Standardizing log format in integrated channels learner data export.

[3.8.8] 2020-09-15
-------------------

* Fixing the construction of the next param in the proxy login view for SSO.

[3.8.7] 2020-09-15
-------------------

* Adding more informative logs to the integrated channels.

[3.8.6] 2020-09-15
-------------------

* Using viewname in reverse as part of args to prevent IndexOutOfRange exception

[3.8.5] 2020-09-14
-------------------

* Add a field to EnterpriseCustomer to disable main menu navigation for integrated channel customer users.

[3.8.4] 2020-09-14
-------------------

* Add a field for enabling analytics screen in the admin portal for an EnterpriseCustomer.

[3.8.3] 2020-09-14
-------------------

* Add management command to create DSC records.

[3.8.2] 2020-09-11
-------------------

* Course and Course Run enrollment_url now points to learner portal course page if LP enabled.

[3.8.1] 2020-09-10
-------------------

* Canvas channel discovery improvements assorted changes.

[3.8.0] 2020-09-09
-------------------

* Assign "enterprise_admin" system-wide role to pending admin users when registering their user account.

[3.7.8] 2020-09-09
-------------------

* Fixes migration mismatch for Canvas models.

[3.7.7] 2020-09-04
------------------

* The ``seed_enterprise_devstack_data`` management command now accepts an enterprise name when creating an enterprise,
  and the learner portal is activated by default.

[3.7.6] 2020-09-09
-------------------

* Adds the learner data exporter and transmitter to the Canvas integrated channel.

[3.7.5] 2020-09-08
-------------------

* Celery version is now upgraded to latest one

[3.7.4] 2020-09-04
-------------------
* Adds support to capture contract discounts from the Enrollment API by adding ``default_contract_discount``
  to the ``EnterpriseCustomer`` model and passing it to ecommerce when creating orders

[3.7.3] 2020-09-01
-------------------

* Override the ``EnterpriseContentCatalog.save()`` method to sync the ``content_filter`` from an associated
  ``EnterpriseCatalogQuery``, if appropriate.
* Add some logging to the ``update_enterprise_catalog_query`` signal.

[3.7.2] 2020-09-01
-------------------

* The ``seed_enterprise_devstack_data`` management command is now idempotent when creating an enterprise,
  and creates users and operator roles for the license-manager and enterprise-catalog workers.

[3.7.1] 2020-08-28
-------------------

* Also send course image_url to Canvas when creating course.

[3.7.0] 2020-08-27
-------------------

* Fixed Duplicate Calls to OCN API.

[3.6.9] 2020-08-26
-------------------

* Return requested user's linked enterprises only. For staff user return all enterprises.

[3.6.8] 2020-08-26
-------------------

* Added course update and deletion capabilities to the canvas integrated channel.

[3.6.7] 2020-08-26
-------------------

* Changed strings in Manage Learners DSC view.

[3.6.6] 2020-08-24
-------------------

* Added a fix for "Manual Order Not Fulfilled" bug.

[3.6.5] 2020-08-24
-------------------

* Added course mode in ecommerce manual enrollment API.

[3.6.4] 2020-08-18
-------------------

* Canvas transmitter implementation for course creation

[3.6.3] 2020-08-19
-------------------

* Adding Django admin forms for Canvas integration config and cleanup on models.

[3.6.2] 2020-08-17
-------------------

* Adding Canvas integrated channels API endpoint for the oauth process completion

[3.6.1] 2020-08-17
-------------------

* Added logging in enrollment endpoint for test purposes.

[3.6.0] 2020-08-12
-------------------

* ENT-2939: removing waffle flag and utility function used in enterprise-catalog transition


[3.5.4] 2020-08-12
-------------------

* Fixed date format in Cornerstone catalog sync call


[3.5.3] 2020-08-11
-------------------

* Fix permissions issue with license_revoke endpoint in LicensedEnterpriseCourseEnrollmentViewSet.

[3.5.2] 2020-08-11
-------------------

* Add Content Metadata Exporter for Canvas Integration.

[3.5.1] 2020-08-11
-------------------

* Add client instantiation and oauth validation for Canvas integration.

[3.5.0] 2020-08-10
------------------

* Add `update_course_enrollment_mode_for_user` method to the EnrollmentApiClient.
* Create new API endpoint to update the mode for a user's licensed enterprise course enrollments when their enterprise license is revoked.
* Introduce new course run status for `saved_for_later`.
* On revocation of an enterprise license, mark the user's licensed course enrollments as `saved_for_later` and `is_revoked`.

[3.4.40] 2020-08-05
-------------------

* Create fresh migrations from scratch for Canvas since this app is yet to run migrations in platform.

[3.4.39] 2020-08-04
-------------------

* Remove field 'key' from a canvas integrated_channel model (but not migration yet), step 2/3

[3.4.38] 2020-08-04
-------------------

* Migration to remove ``banner_border_color`` and ``banner_background_color`` branding config fields.

[3.4.37] 2020-08-04
-------------------

* Add new field client_id to canvas model for removing older key field (step 1/3)

[3.4.36] 2020-08-04
-------------------

* Remove references to deprecated ``banner_border_color`` and ``banner_background_color`` branding config fields.

[3.4.35] 2020-08-04
-------------------

* Add postman collection for Canvas integrated channel

[3.4.34] 2020-08-03
-------------------

* Migration to copy old color field values to new field.

[3.4.33] 2020-08-03
-------------------

* Add BrandingConfiguration primary/secondary/tertiary color fields.

[3.4.32] 2020-07-31
-------------------

* Add Canvas integrated_channel first cut.

[3.4.31] 2020-07-30
-------------------

* The PendingEnterpriseCustomerUser create action will create an EnterpriseCustomerUser
  if an ``auth.User`` record with the given user_email already exists.

[3.4.30] 2020-07-29
-------------------

* Add flag to sync updates in an EnterpriseCatalogQuery with its associated EnterpriseCustomerCatalogs.
* Create a post_save signal to overwrite the content_filter with the update.
* Changes should also be sent to the Enterprise Catalog service.

[3.4.29] 2020-07-29
-------------------

* Added new view for requesting the DSC for learners for specific course.

[3.4.28] 2020-07-24
-------------------

* Add query params to proxy login redirect for new welcome template to be rendered.
* Fixing proxy_login SSO redirect, adding default next param from proxy_login.

[3.4.27] 2020-07-23
-------------------

* Adds hide_course_original_price field to the serializer for the EnterpriseCustomer endpoint.

[3.4.26] 2020-07-20
-------------------

* Adds proxy login view to allow unauthenticated enterprise learners to login via existing flow from the learner portal.

[3.3.26] 2020-07-17
-------------------

* Uses correct course mode slugs during enrollment from GrantDataSharingPermissions.

[3.3.25] 2020-07-16
-------------------

* Use the GrantDataSharingPermissions view to enroll licensed users in courses

[3.3.24] 2020-07-15
-------------------

* Remove get_due_dates and always return an empty list for due_dates

[3.3.23] 2020-07-13
-------------------

* Remove unnecessary data migration

[3.3.22] 2020-07-13
-------------------

* Final removal of marked_done field

[3.3.21] - 2020-07-10
---------------------

* Gracefully handle when list of subjects for content metadata contains either a list of strings and list of dictionaries


[3.3.20] - 2020-07-09
---------------------
* Added new SAML Config option to EnterpriseCustomer in Django admin.

[3.3.19] - 2020-07-08
---------------------

* Remove database references to marked_done.

[3.3.18] - 2020-07-07
---------------------

* Admin dashboard rules predicates now pass an object into the edx-rbac utility functions.


[3.3.17] - 2020-07-07
---------------------
* Created LicensedEnterpriseCourseEnrollment.


[3.3.16] - 2020-07-02
---------------------

* Change marked_done on EnterpriseCourseEnrollment mode nullable.

[3.3.15] - 2020-06-30
---------------------

* Added health checks for enterprise service.

[3.3.14] - 2020-06-30
---------------------

* Added saved_for_later field to the EnterpriseCourseEnrollment model. This will eventually replace the marked_done field.

[3.3.13] - 2020-06-29
---------------------

* Changed GrantDataSharingPermission to redirect to the intended course instead of dashboard, if consent is not required

[3.3.12] - 2020-06-27
---------------------

* Repair invalid key references in Discovery API Client method.

[3.3.11] - 2020-06-25
---------------------

* Restore EnterpriseCatalogQuery functionality to previous state.

[3.3.10] - 2020-06-24
---------------------

* xAPI: Include course UUID in activity extensions collection

[3.3.9] - 2020-06-24
---------------------

* Remove verbose names from EnterpriseCourseEnrollment model Meta class

[3.3.8] - 2020-06-23
---------------------

* Add support to override enrollment attributes for learners

[3.3.7] - 2020-06-19
---------------------

* Bug fix: Added missing migration for content_filter validation changes.

[3.3.6] - 2020-06-17
---------------------

* Add validation for content_filter subfields in EnterpriseCatalogQuery and EnterpriseCustomerCatalog

[3.3.5] - 2020-06-17
---------------------

* Update processing of marked_done field slightly for cleaner boolean usage in client

[3.3.4] - 2020-06-15
---------------------

* Update GrantDataSharingPermissionView to accept both; course_run_id as well as course_key


[3.3.3] - 2020-06-12
---------------------

* Exclude unpublished course runs when determining available/enrollable status


[3.3.2] - 2020-06-10
---------------------

* Added status key to default content filter for EnterpriseCustomerCatalog.


[3.3.1] - 2020-06-10
---------------------

* Added marked_done field in /enterprise_course_enrollments/ response


[3.3.0] - 2020-06-09
---------------------

* xAPI Integrated Reporting Channel, Version 2


[3.2.22] - 2020-06-09
---------------------

* Added rollback for EnterpriseCourseEnrollment enroll

[3.2.21] - 2020-06-03
---------------------

* Downgrade an error log to a warning to reduce alert noise


[3.2.20] - 2020-06-01
---------------------

* Suppress the 404 exception in get_enterprise_catalog when we expect it
* Add enterprise_customer_uuid to an error message to be more informative
* Delete "enterprise_learner" role assignment when an EnterpriseCustomerUser record is soft deleted (i.e., `linked` attribute is False)
* Update seed_enterprise_devstack_data command to include name on user profiles when creating enterprise users


[3.2.19] - 2020-06-01
---------------------

* Updating the catalog preview URL to use the Catalog Service


[3.2.18] - 2020-05-28
---------------------

* Added the enterprise slug login functionality.


[3.2.17] - 2020-05-27
---------------------

* Improve xAPI enrollment/completion event filtering, transmitting, and recording


[3.2.16] - 2020-05-27
---------------------

* Removing caniusepython3 as it is no longer needed since python3 upgrade.


[3.2.15] - 2020-05-26
---------------------

* Improve EnterpriseRoleAssignment exception messaging


[3.2.14] - 2020-05-19
---------------------

* Converting UUID fields to string for use in can_use_enterprise_catalog


[3.2.13] - 2020-05-15
---------------------

* Added can_use_enterprise_catalog utility function to exclude enterprises from the transition to enterprise-catalog


[3.2.12] - 2020-05-13
---------------------

* Created migration to `update_or_create` a system-wide enterprise role named `enterprise_catalog_admin`


[3.2.11] - 2020-05-12
---------------------

* Moving the post model save logic for Enterprise Catalog to signals.py.


[3.2.10] - 2020-05-08
---------------------

* Updated EnterpriseCustomerCatalogAdmin save hook to check if a corresponding catalog exists in the enterprise-catalog service. If it does, the save hook will update the existing catalog; otherwise, a new catalog will be created.
* Added extra logging when syncing Enterprise Catalog data to the Enterprise Catalog Service.


[3.2.9] - 2020-05-08
--------------------

* Added a flag to enable the slug login for an enterprise customer.


[3.2.8] - 2020-05-07
--------------------

* Makes the data sharing consent template guard against empty/null branding configuration logo values.


[3.2.7] - 2020-05-07
--------------------

* Added extra logging in 'create_enterprise_course_enrollments' management command.


[3.2.6] - 2020-05-06
--------------------

* Added use of traverse_pagination for get_content_metadata in the enterprise_catalog api client.


[3.2.5] - 2020-05-06
--------------------

* Pass enterprise customer's name to enterprise-catalog service during create/update of enterprise catalogs
* Refactor `migrate_enterprise_catalogs` management command to check if a catalog already exists in the enterprise-catalog service. If a catalog already exists, it will be updated with a PUT request; otherwise, a new catalog will be created with a POST request.


[3.2.4] - 2020-05-06
--------------------

* Specified python3.5 version for PyPI release


[3.2.3] - 2020-05-06
--------------------

* Removed support for Django<2.2 & Python3.6
* Added support for python3.8.
* Changes to use catalog query content filter if defined instead of catalog content filter.


[3.2.2] - 2020-05-05
--------------------

* Made enrollment reason optional when linking learners without enrollment.


[3.2.1] - 2020-05-04
--------------------

* Added extra logging in 'create_enterprise_course_enrollments' management command.


[3.2.0] - 2020-04-23
--------------------

* Squashed the sap_success_factors and integrated_channel app migrations.


[3.1.3] - 2020-04-23
--------------------

* Revised "end date" window for determining course active/inactive status in catalog API responses.


[3.1.2] - 2020-04-21
--------------------

* Added extra exception handling in `create_enterprise_course_enrollments` management command.


[3.1.1] - 2020-04-20
--------------------

* removed get_cache_key and using it from edx-django-utils.


[3.1.0] - 2020-04-14
--------------------

* Squashed the enterprise app migrations.


[3.0.15] - 2020-04-14
---------------------

* Fixed HTML tags bug from short course description in enterprise course enrollment page


[3.0.14] - 2020-04-10
---------------------

* Fixing the traversal of results in get_content_metadata for the enterprise-catalog API client


[3.0.13] - 2020-04-10
---------------------

* Switch catalog_contains_course method to use enterprise catalog service behind waffle sample


[3.0.12] - 2020-04-10
---------------------

* Add USE_ENTERPRISE_CATALOG waffle sample, and remove USE_ENTERPRISE_CATALOG waffle flag
* Switch the use of waffle.flag_is_active to waffle.sample_is_active
* Updates the EnterpriseCatalogApiClient to make the user argument optional. If the user argument is not provided, it will use the "enterprise_worker" user instead
* No longer passes user to the EnterpriseCatalogApiClient during initialization in places where a request and/or user object doesn't already exist


[3.0.11] - 2020-04-10
---------------------

* Fix issue with matching urls for redirect to enterprise selection page


[3.0.10] - 2020-04-08
---------------------

* Use the USE_ENTERPRISE_CATALOG waffle flag for transitioning integrated channels to using the enterprise-catalog service


[3.0.9] - 2020-04-08
--------------------

* Add USE_ENTERPRISE_CATALOG waffle flag
* Switch get_course, get_course_run, get_program, and get_course_and_course_run methods to use enterprise catalog service behind waffle flag


[3.0.8] - 2020-04-08
--------------------

* Converted the EnrollmentApiClient to JWT client.


[3.0.7] - 2020-04-07
--------------------

* Additional xAPI transmission workflow logging


[3.0.6] - 2020-04-06
--------------------

* Added support for bypassing enterprise selection page for enrollment url triggered login


[3.0.5] - 2020-03-31
--------------------

* Added "active" key in enterprise_catalog API for "course" content_type if the "course" has "course_run" available for enrollment.


[3.0.4] - 2020-03-31
--------------------

* Removed the 'EDX_API_KEY' from CourseApiClient.


[3.0.3] - 2020-03-27
--------------------

* Updated enterprise-catalog endpoint urls to match rename

[3.0.2] - 2020-03-26
--------------------

* Improved xApi logging to include statement and LRS endpoint'

[3.0.1] - 2020-03-18
--------------------

* Updated xApi integrated channel to use the updated CourseOverview method 'get_from_ids()'

[3.0.0] - 2020-03-16
--------------------

* Removed use of Bearer Authentication

[2.5.5] - 2020-03-13
--------------------

* Add field for enabling subscription management screen in the admin portal to EnterpriseCustomer.

[2.5.4] - 2020-03-12
--------------------

* Reset authentication cookies on enterprise selection to update JWT cookie with user's enterprise

[2.5.3] - 2020-03-11
--------------------

* Added the salesforce opportunity_id in manage learner django admin.

[2.5.2] - 2020-03-10
--------------------

* Fixed formatting on JSON fields in django admin forms

[2.5.1] - 2020-03-05
--------------------

* Added new data type for enterprise report configurations

[2.5.0] - 2020-03-03
--------------------

* Removing enterprise_learner_portal_hostname from ent cust model (including api)

[2.4.2] - 2020-02-27
--------------------

* Removed the code for enrolling the program from manage learner django admin panel.

[2.4.1] - 2020-02-26
--------------------

* Update log level from INFO to DEBUG for transmit_content_metadata management command

[2.4.0] - 2020-02-25
--------------------

* Restricted PendingEnterpriseCustomerUser to be linked with only one EnterpriseCustomer at a time

[2.3.9] - 2020-02-17
--------------------

* Added discount percentage support in pending enrollment use case.

[2.3.8] - 2020-02-10
--------------------

* Added totalHours field for successfactors completion event

[2.3.7] - 2020-02-07
--------------------

* Learner attached to multiple enterprises, logging in via SSO should be taken to Enterprise selection page

[2.3.6] - 2020-02-06
--------------------

* Fixed learner data transmission command when grades API return `user_not_enrolled` error

[2.3.4] - 2020-02-04
--------------------

* Remove totalHours field from content metadata export

[2.3.3] - 2020-02-03
--------------------

* Added exception handling for enrollment api calls during manual enrollment

[2.3.2] - 2020-01-31
--------------------

* Adding contact_email to enterprisecustomer admin form

[2.3.1] - 2020-01-29
---------------------

* Updated calls to `manual enrollments api` to include enterprise customer info

[2.3.0] - 2020-01-29
--------------------

* Add soft deletion support for EnterpriseCustomerUser model

[2.2.0] - 2020-01-28
--------------------

* Adding new fields to EnterpriseCustomer and EnterpriseCustomerBrandingConfiguration models

[2.1.7] - 2020-01-28
--------------------

* Revert Edx-Api-Key-replacement-changes

[2.1.6] - 2020-01-27
--------------------

* Updating enterprise catalog migration management command

[2.1.5] - 2020-01-27
--------------------

* Added totalHours field for successfactors export

[2.1.4] - 2020-01-24
--------------------

* add boolean field to track linked/unlinked EnterpriseCustomerUser records

[2.1.03] - 2020-01-24
---------------------

* Code refactor and ability to send learner completion if grade is changed

[2.1.01] - 2020-01-21
---------------------

* Initialized EnrollmentApiClient with enterprise service worker user

[2.1.0] - 2020-01-16
--------------------

* Added hooks to sync EnterpriseCustomerCatalog creation, deletion, and model updates in Django Admin to the new enterprise-catalog service

[2.0.50] - 2020-01-16
---------------------

* Replaced EnrollmentApiClientJwt name back to original client's name.

[2.0.49] - 2020-01-15
---------------------

* Added management command to reset SAPSF completion data.

[2.0.48] - 2020-01-14
---------------------

* Updated enterprise catalog client json formatting.

[2.0.47] - 2020-01-13
---------------------

* Replaced Edx-Api-Key in the remaining endpoints of EnrollmentApiClient

[2.0.46] - 2020-01-10
---------------------

* Introduced management command to migrate enterprise catalog data to new service.

[2.0.45] - 2020-01-09
---------------------

* ENT-2489 | Extracting JSON from discovery service response to calculate size

[2.0.43] - 2020-01-08
---------------------

* Replaced Edx-Api-Key in the ThirdPartyAuthApiClient
* Changed the client in one endpoint of ThirdPartyAuthApiClient
* Endpoint name: model-EnterpriseCustomerUser

[2.0.42] - 2020-01-07
---------------------

* Updated context for user with multiple linked enterprises

[2.0.41] - 2020-01-06
---------------------

* Added enterprise discount percentage in a manual enrollment

[2.0.40] - 2020-01-06
---------------------

* Replaced Edx-Api-Key in the EnrollmentApiClient
* Changed the client in one endpoint of EnrollmentApiClient
* Endpoint name: admin-views-EnterpriseCustomerManageLearnersView

[2.0.39] - 2020-01-06
---------------------

* Replaced Edx-Api-Key in the CourseApiClient
* Changed the client in one endpoint of CourseApiClient
* Endpoint name: exporters-learnerdata

[2.0.38] - 2020-01-02
---------------------

* Changed logging of response size from 2.0.37 (ENT-2489) to use size of response in bytes

[2.0.37] - 2020-01-02
---------------------

* Added logging of response size when requests are made to discovery service for data not in cache

[2.0.36] - 2019-12-30
---------------------

* Use `edx-tincan-py35` PYPI package instead of downloading via git

[2.0.35] - 2019-12-30
---------------------

* Version upgrade for edx-rbac

[2.0.34] - 2019-12-24
---------------------

* Disabled the manual enrollment orders for audit mode enterprise learners.

[2.0.33] - 2019-12-23
---------------------

* Added ability to include or exclude date from the report configuration file name.

[2.0.32] - 2019-12-17
---------------------

* Aligned xAPI statement formats with TinCan/Rustici standards
* While uploading bulk users in 'manager learners' from django admin, better handling if invalid encoding found.

[2.0.31] - 2019-12-11
---------------------

* Added ADR for Multiple User Enterprises.

[2.0.30] - 2019-12-04
---------------------

* Get the enterprise_customer linked with SAML and mark it active.

[2.0.29] - 2019-12-04
---------------------

* Update the enterprise customer in the session in case of customer with multiple linked enterprises

[2.0.28] - 2019-12-3
---------------------

* Added logic to set the EnterpriseCourseEnrollmentSource for the Enterprise Enrollments through offers and management task.

[2.0.27] - 2019-11-26
---------------------

* Make the SAML enterprise active at login and de-activate other enterprises learner is linked to.

[2.0.26] - 2019-11-26
---------------------

* Updated xapi exports with an active enterprise setting for users with multiple linked enterprises.

[2.0.25] - 2019-11-22
---------------------

* Added logic to set the EnterpriseCourseEnrollmentSource for the Enterprise Enrollments background task.

[2.0.24] - 2019-11-21
---------------------

* Added logic to set the EnterpriseCourseEnrollmentSource for Enterprise Enrollments by URL.

[2.0.23] - 2019-11-20
---------------------

* Display enterprise course enrollments separate from non-enterprise course enrollments in the "Enterprise Customer Learner" Django admin form

[2.0.22] - 2019-11-18
---------------------

* Custom get function in EnterpriseCustomerUserManager to enable multiple user enterprises.

[2.0.21] - 2019-11-14
---------------------

* Remove success url validation for select enterprise page.

[2.0.20] - 2019-11-13
---------------------

* Added Source to Enterprise API Enrollments.

[2.0.19] - 2019-13-08
---------------------

* Add manual enrollment audit creation for enrollments created in Manage Learners form.

[2.0.19] - 2019-11-13
---------------------

* Sorted results of enterprise-learner API by active flag in descending order so active enterprises are on the top

[2.0.18] - 2019-11-13

---------------------

* Better handling when Integrated Channels return unexpected results


[2.0.17] - 2019-11-08
---------------------

* Added in models to track enterprise enrollment source and updated the Enterprise Course Enrollments and PendingEnrollments to track that source.

[2.0.16] - 2019-11-07
---------------------

* Address defect ENT-2463. Add protection within EnterpriseCustomerUser model in enroll method during course enrollments.

[2.0.15] - 2019-11-07
---------------------

* Added missing migration for EnterpriseCustomerUser

[2.0.14] - 2019-11-07
---------------------

* Add Enterprise selection page to allow a learner to select one of linked enterprises

[2.0.13] - 2019-11-07
---------------------

* Add manual order creation to enterprise manual enrollment admin form

[2.0.12] - 2019-11-06
---------------------

* Update 'EnterpriseCustomerUser' model. Add 'create_order_for_enrollment'. Called during 'enroll'. Will create an ecommerce order for pending course enrollments.

[2.0.11] - 2019-11-06
---------------------

* Add management command to populate sample enterprise data in the LMS within devstack

[2.0.10] - 2019-10-29
---------------------

* Add method to Ecommerce API client to call the manual enrollment order API

[2.0.9] - 2019-10-28
---------------------

* Updated image url field in content metadata export for cornerstone and degreed

[2.0.8] - 2019-10-22
---------------------

* Adding logging to search/all/ endpoint in discovery api client

[2.0.7] - 2019-10-21
---------------------

* Added certificate and grades api calls for transmitting learner export to integrated channels

[2.0.6] - 2019-10-18
---------------------

* Add query_param to remove expired course runs from /enterprise/api/v1/enterprise_catalogs/UUID/ endpoint

[2.0.5] - 2019-10-15
---------------------

* Adding migration file to remove EnterpriseCustomerEntitlement from table schema

[2.0.4] - 2019-10-10
--------------------

* Added preview button for EnterpriseCustomerCatalogs in EnterpriseCustomer admin page


[2.0.3] - 2019-10-09
---------------------

* Add message box to code management page and admin portal

[2.0.2] - 2019-10-07
--------------------

* Updating create_enterprise_course_enrollment task to accept object ids instead of python objects to play nicely with async.
* Also converts course_id to str before handing it to task to play nicely with async.

[2.0.1] - 2019-10-07
--------------------

* Commenting out code while troubleshooting signal issue in the LMS

[2.0.0] - 2019-10-02
---------------------

* Removing EnterpriseCustomerEntitlement code

[1.11.0] - 2019-10-02
---------------------

* Adding post-save receiver to spin off EnterpriseCourseEnrollment creation tasks on CourseEnrollment creation signals

[1.10.8] - 2019-10-01
---------------------

* Resolved issue with content_metadata image_url.

[1.10.7] - 2019-09-25
---------------------

* Added support to transmit single learner data.

[1.10.6] - 2019-09-25
---------------------

* Added ability set supported languages in Cornerstone Global Config.

[1.10.5] - 2019-09-23
---------------------

* Updating enterprise_learner_portal LMS API calls to refer to new function locations in the LMS.


[1.10.4] - 2019-09-05
---------------------

* Added new endpoint basic_list to EnterpriseEnrollment.

[1.10.3] - 2019-09-19
---------------------
* Add enable_portal_reporting_config_screen field to EnterpriseCustomer model.
* Add enable_portal_reporting_config_screen to EnterpriseCustomerSerializer.


[1.10.2] - 2019-09-18
---------------------
* Added ability to set password on reporting configuration.

[1.10.1] - 2019-09-16
---------------------

* Upgrading requirements.

[1.10.0] - 2019-09-16
---------------------

* Add learner portal configuration fields to EnterpriseCustomer model.

[1.9.12] - 2019-09-06
---------------------

* Implement "move to completed" functionality for Enterprise Enrollments.

[1.9.11] - 2019-09-05
---------------------

* Add new field 'marked_done' to EnterpriseCourseEnrollment.

[1.9.10] - 2019-09-04
---------------------

* Improved enterprise enrollment workflow logging.

[1.9.9] - 2019-08-29
--------------------

* Updated learner portal enrollments endpoint to require an enterprise id.

[1.9.8] - 2019-08-29
--------------------

* Corrected missing db migration data for the EnterpriseCustomerReportingConfigurations model

[1.9.7] - 2019-08-28
--------------------

* Added API endpoints for EnterpriseCustomerReportingConfigurations and updated permissions to use Feature role based auth.

[1.9.6] - 2019-08-23
--------------------

* Added XAPILearnerDataTransmissionAudit model for xapi integrated channel.

[1.9.5] - 2019-08-21
--------------------

* Preventing another error in enterprise_learner_portal serializer when certificate info is None.

[1.9.4] - 2019-08-20
--------------------

* Adding type check to enterprise_learner_portal serializer.
* Adding enterprise_learner_portal to quality check commands.

[1.9.3] - 2019-08-20
--------------------

* Fix for include course run dates and pacing type in the course description sent to SAP. Prior release (1.9.2) did not include bumping the version in __init__.py.

[1.9.2] - 2019-08-20
--------------------

* Include course run dates and pacing type in the course description sent to SAP.

[1.9.1] - 2019-08-19
--------------------

* Added enterprise_learner_portal to MANIFEST.in file to recursively grab files app on build
* Minor fixes to typos and an image link

[1.9.0] - 2019-08-12
--------------------

* Adding enterprise_learner_portal app to support data needs of frontend enterprise learner portal app

[1.8.9] - 2019-08-15
--------------------

* Remove tincan from src directory

[1.8.8] - 2019-08-01
--------------------

* For CornerstoneCourseListAPI handled corner cases for default values.

[1.8.7] - 2019-07-31
--------------------

* Added history models for PendingEnrollment and PendingEnterpriseCustomerUser.
* Sending default values for required fields in Cornerstone Course List API

[1.8.6] - 2019-07-25
--------------------

* Add/Update logs for GrantDataSharingPermissions and DataSharingConsentView views to improve monitoring.

[1.8.5] - 2019-07-25
--------------------

* Change coupon code request email from address.

[1.8.4] - 2019-07-24
--------------------

* Introduce enterprise catalog queries.

[1.8.3] - 2019-07-24
--------------------

* Upgrade python requirements.

[1.8.2] - 2019-07-23
--------------------

* Log success of coupon code request email send.

[1.8.1] - 2019-07-22
--------------------

* Show linked enterprise customer on `Enterprise Customer Learners` and `System wide Enterprise User Role Assignments` admin screen

[1.8.0] - 2019-07-22
--------------------

* Replace edx-rbac jwt utils with edx-drf-extensions jwt utils

[1.7.3] - 2019-07-19
--------------------

* Change the way we declare dependencies so we can avoid breaking make upgrade in edx-platform.

[1.7.2] - 2019-07-18
--------------------

* Added ability to send user's progress to cornerstone


[1.7.1] - 2019-07-15
--------------------

* Reverted page size of SAPSF inactive user results from 1000 to 500

[1.7.0] - 2019-07-15
--------------------

* Pin certain constraints from edx-platform so that edx-enterprise will install properly there.

[1.6.23] - 2019-07-15
---------------------

* Upgrade python requirements

[1.6.22] - 2019-07-11
---------------------

* Revert changes made in 1.6.20

[1.6.21] - 2019-07-11
---------------------

* Added additional logging for enterprise api

[1.6.20] - 2019-07-10
---------------------

* Updated catalog preview URL on enterprise customer catalog admin list display

[1.6.19] - 2019-07-09
---------------------

* Added ability to skip keys if their value is None for content exporter

[1.6.18] - 2019-06-24
---------------------

* Changed page size of SAPSF inactive user results from 500 to 1000

[1.6.17] - 2019-06-20
---------------------

* Fixed Server Error on enterprise course enroll url caused by week_to_complete None value

[1.6.16] - 2019-06-20
---------------------

* Capture user attributes sent by cornerstone

[1.6.15] - 2019-06-18
---------------------

* Fix error where the search/all/ endpoint in discovery is called with course_key=None

[1.6.14] - 2019-06-18
---------------------

* Pass language code instead of language name in languages field of course-list API for cornerstone

[1.6.13] - 2019-06-17
---------------------

* Improved logging of `unlink_inactive_sap_learners` command and matching social auth user by `uid` field

[1.6.12] - 2019-06-14
---------------------

* Updated discovery clients to always call the enterprise customer site if available

[1.6.11] - 2019-06-14
---------------------

* Update the format of course_duration in xAPI payload data.

[1.6.10] - 2019-06-13
---------------------

* Remove old catalog model field.

[1.6.9] - 2019-06-12
--------------------

* Install django-filter so this app is compatible with newer DRF packages.

[1.6.8] - 2019-06-11
--------------------

* Fix error in enrollment flow caused by the way course keys were parsed.

[1.6.7] - 2019-06-11
--------------------

* added enable_audit_data_reporting in EnterpriseCustomerSerializer

[1.6.6] - 2019-06-10
--------------------

* Use OAuth2AuthenticationAllowInactiveUser as oauth2 authentication instead of BearerAuthentication for course-list API.

[1.6.5] - 2019-06-06
--------------------

* Use edx-rbac functions and pin edx-rbac so that we can continue to release edx-enterprise.

[1.6.4] - 2019-06-05
--------------------

* Upgrade packages to get latest edx-drf-extensions version.

[1.6.3] - 2019-06-04
--------------------

* Remove RBAC waffle switch

[1.6.2] - 2019-05-31
--------------------

* Remove old style catalogs

[1.6.1] - 2019-05-30
--------------------

* Fallback to request.auth if JWT cookies are not found.

[1.6.0] - 2019-05-29
--------------------

* Added new integrated channel `cornerstone` with course-list API.

[1.5.9] - 2019-05-27
--------------------

* Reverting changes from 1.5.6.

[1.5.8] - 2019-05-24
--------------------

* Bumping version to 1.5.8. 1.5.7 was tagged and released without actually bumping the version

[1.5.7] - 2019-05-24
--------------------

* Updating get_paginated_content ent catalog method to use count value given from discovery service

[1.5.6] - 2019-05-24
--------------------

* Fix the way a course identifier is found for a given course run.

[1.5.5] - 2019-05-21
--------------------

* Clean up rbac authorization related waffle switches and logic

[1.5.4] - 2019-05-20
--------------------

* Updating test packages to be inline with edx-platform. Specifically Bleach >2.1.3

[1.5.3] - 2019-05-16
--------------------

* Add total number of weeks to view from data consent screen

[1.5.2] - 2019-05-15
--------------------

* Remove usages of get_decoded_jwt_from_request from rbac in favor of get_decoded_jwt from edx-drf-extensions

[1.5.1] - 2019-05-09
--------------------

* Updating consent granted view to redirect to dashboard if consent is not required

[1.5.0] - 2019-05-08
--------------------

* Add sync_learner_profile_data flag to data returned by enterprise-learner endpoint

[1.4.10] - 2019-05-08
---------------------

* Add enterprise customer column in the list_display admin interface for `SystemWideEnterpriseUserRoleAssignment`
* Update `SystemWideEnterpriseUserRoleAssignment` admin interface search to support search by enterprise customer

[1.4.9] - 2019-05-02
--------------------

* Upgrade edx-rbac version

[1.4.8] - 2019-04-26
--------------------

* Reduce course mode match exception log level

[1.4.7] - 2019-04-17
--------------------

* Fix invalid object attribute references in exception message

[1.4.6] - 2019-04-17
--------------------

* Stop masking discovery call failures from the client for enterprise catalog endpoint calls.

[1.4.5] - 2019-04-12
--------------------

* Revise course mode match exception message in CourseEnrollmentView.

[1.4.4] - 2019-04-11
--------------------

* Revise course load exception message in CourseEnrollmentView.

[1.4.3] - 2019-04-11
--------------------

* Added `availability` key to default content filter for ECC.

[1.4.2] - 2019-04-11
--------------------

* Update `assign_enterprise_user_roles` management command to also assign catalog and enrollment api admin roles.

[1.4.1] - 2019-04-10
---------------------

* Update `RouterView` if user is already enrolled in course run of a course then user will land on that course_run.

[1.4.0] - 2019-04-08
--------------------

* Add new rbac permission checks to enterprise api endpoints.

[1.3.11] - 2019-04-07
---------------------

* Update context for `enterprise-openedx-operator` role.

[1.3.10] - 2019-04-03
---------------------

* Provide ability to add ECE even if course is closed from manage learners admin interface.

[1.3.9] - 2019-03-29
--------------------

* Update role metadata for `edx-openedx-operator` role.

----------

[1.3.8] - 2019-03-29
--------------------

* Update `assign_enterprise_user_roles` management command to also assign enterprise operator role.

[1.3.7] - 2019-03-28
--------------------

* Add data migration for adding edx enterprise operator role.

[1.3.6] - 2019-03-27
--------------------

* Introduce rbac models for feature specific roles within edx-enterprise.

[1.3.5] - 2019-03-22
--------------------

* Assign an enterprise learner role to new EnterpriseCustomerUser.

[1.3.4] - 2019-03-21
--------------------

* Management command to assign enterprise roles to users.

[1.3.3] - 2019-03-21
--------------------

* Fixed error in enrollment flow when audit track is selected and no DSC required.

[1.3.2] - 2019-03-18
--------------------

* Adding django admin for SystemWideEnterpriseUserRoleAssignments.

[1.3.1] - 2019-03-13
--------------------

* Optimizations around unlinking of SAP Success factor inactive users

[1.3.0] - 2019-03-07
--------------------

* Introducing Enterprise System Wide Roles and edx-rbac.

[1.2.12] - 2019-02-15
---------------------

* Updating enterprise views with new logging
* Updating enterprise views to render new error page in a number of circumstances

[1.2.11] - 2019-02-07
---------------------

* Allow admins with enterprise permissions to edit Data Sharing Consent Records


[1.2.10] - 2019-01-30
---------------------

* Include Enterprise Catalog UUID in Enterprise Customer django admin inline.

[1.2.9] - 2019-01-23
--------------------

* Upgrade requirements, and add code-annotations.
* Add PII annotations to all apps in this repo.
* Enable PII checking during CI.

[1.2.8] - 2019-01-22
--------------------

* Revert 1.2.4 to restore DSC functionality.

[1.2.7] - 2019-01-18
--------------------

* Replace error level log with info level log when enterprise user is not enrolled in course yet and the `transmit_learner_data` command is run

[1.2.5] - 2019-01-16
--------------------

* Updating launch_points data in SapSuccessFactorsContentMetadataExporter so SuccessFactors can be mobile ready

[1.2.4] - 2019-01-16
--------------------

* Remove HandleConsentEnrollment view and replaced with a function inside GrantDataSharingPermissions view. Removed
  GET side effect

[1.2.3] - 2019-01-10
---------------------

* Add management command "unlink_inactive_sap_learners" to unlink inactive SAP learners from the related enterprises

[1.2.2] - 2019-01-09
---------------------

* Update styling for future courses start date visibility

[1.2.1] - 2018-12-21
---------------------

* Handle /search/all/ endpoint large catalog queries to discovery through HTTP POST

[1.2.0] - 2018-12-19
---------------------

* Updating the course grade api url called in lms api

[1.1.4] - 2018-12-19
---------------------

* Upgrade django-simple-history required version

[1.1.3] - 2018-12-18
---------------------

*  Add option on EnterpriseCustomer for displaying code management in portal

[1.1.2] - 2018-12-12
---------------------

* Update EnterpriseCustomer model to introduce customer type field

[1.1.1] - 2018-12-11
---------------------

* Use LMS-defined segment track() method

[1.1.0] - 2018-12-06
---------------------

* Updating EnterpriseCustomerReportingConfiguration model. ManyToMany relationship with EnterpriseCustomerCatalog
* Updating EnterpriseCustomerReportingConfigurationAdminForm validation
* Updating EnterpriseCustomerReportingConfigurationSerializer

[1.0.6] - 2018-11-28
---------------------

* Added username and user email in EnterpriseCustomerUserAdmin list display.
* Added search by username and user email in EnterpriseCustomerUserAdmin.

[1.0.5] - 2018-11-14
---------------------

* Added enterprise api for requesting additional coupon codes.

[1.0.4] - 2018-11-07
---------------------

* Make HTTP POST request to get catalog results from discovery.

[1.0.3] - 2018-11-02
---------------------

* Fix translations for enterprise pages.

[1.0.2] - 2018-10-25
---------------------

* Updated EnterpriseCustomerReportingConfiguration model with PGP key

[1.0.1] - 2018-10-24
---------------------

* Made autocohorting API availability based on a configuration option.

[1.0.0] - 2018-10-16
--------------------
* Upgrade edx-drf-extensions with refactored imports.
* Remove Hawthorn testing for upcoming backward incompatible change.

[0.73.6] - 2018-10-04
---------------------
* SuccessFactors: Submit batch/chunk of OCN items to tenants until error status

[0.73.5] - 2018-09-21
---------------------
* Added ability to query enterprises by slug on the with_access_to endpoint

[0.73.4] - 2018-09-17
---------------------

* Added ability to assign cohort upon enrollment.
* Added ability to unenroll in enrollment API.

[0.73.3] - 2018-09-14
---------------------

* Added Country field to the EnterpriseCustomer model.

[0.73.2] - 2018-09-11
---------------------

* Fixed 500 error on enterprise customer admin screen.

[0.73.1] - 2018-08-30
---------------------

* Remove the SailThru flags for enterprise learner when un-linking it from enterprise.

[0.73.0] - 2018-08-21
---------------------

* Changed permission logic and added filtering options for the enterprise with_access_to endpoint.

[0.72.7] - 2018-08-20
---------------------

* Added preview field that takes user to Discovery with elastic search results for the catalog

[0.72.6] - 2018-08-17
---------------------

* Added management command to send course enrollment and course completion info for enterprise customers.

[0.72.5] - 2018-08-09
---------------------

* Revise management command query to include all potentially-applicable enrollment records

[0.72.4] - 2018-08-08
---------------------

* Move some fields from Global Degreed Configuration to Enterprise Degreed Configuration.

[0.72.3] - 2018-08-08
---------------------

* Added LearnerInfoSerializer and CourseInfoSerializer for serializing xAPI payload data.

[0.72.2] - 2018-07-27
---------------------

* Added endpoint to check a user's authorization to Enterprises based on membership in a given django group.

[0.72.1] - 2018-07-26
---------------------

* Added missing migrations for xAPI LRS Configuration model


[0.72.0] - 2018-07-24
---------------------

* Implemented reporting channel of course completion via X-API

[0.71.2] - 2018-07-23
---------------------

* Add thumbnail images in exported metadata content by content type.

[0.71.1] - 2018-07-23
---------------------

* Updated message for invalid Enterprise Customer Catalog references in B2B enrollment workflow.

[0.71.0] - 2018-07-20
---------------------

* Updated TinCanPython package to support python 3
* Updated UUID field to nowrap in admin interface of enterprise customer catalog model.

[0.70.8] - 2018-07-13
---------------------

* Display customer catalog content filter's default value on enterprise customer admin.

[0.70.7] - 2018-07-12
---------------------

* Make customer catalog content filter's default value configurable.

[0.70.6] - 2018-07-09
---------------------

* Pass catalog value only when provided on enterprise course enrollment page.

[0.70.5] - 2018-07-06
---------------------

* Send learner data transmissions to integrated channels by course key and course run id.

[0.70.4] - 2018-07-03
---------------------

* Use query param "catalog" instead of "enterprise_customer_catalog_uuid" for catalog based enterprise discounts.

[0.70.3] - 2018-06-29
---------------------

* Apply enterprise catalog conditional offer by the provided enterprise catalog UUID.

[0.70.2] - 2018-06-28
---------------------

* Modify enterprise branding config API to use enterprise slug as the lookup_field.

[0.70.1] - 2018-06-27
---------------------

* Paginate linked learners list on manage learners Django admin view.

[0.70.0] - 2018-06-26
---------------------

* Add unique slug field to EnterpriseCustomer.

[0.69.6] - 2018-06-25
---------------------

* Update requirements to fix pip install issues and to keep in line with edx-platform.

[0.69.5] - 2018-06-25
---------------------

* Fix the Direct-to-Audit enrollment issue in case of course instead of course run.

[0.69.4] - 2018-06-20
---------------------

* Strip locale values.

[0.69.3] - 2018-06-20
---------------------

* Add and transmit customer specific locales so that SuccessFactors show course title and description.

[0.69.2] - 2018-06-18
---------------------

* Fix the Direct-to-Audit enrollment issue in case of course.

[0.69.1] - 2018-06-07
---------------------

* 500 error when attempting to enroll using course-level URL.

[0.69.0] - 2018-05-31
---------------------

* Add a `progress_v2` option in the reporting config to be used for data API fetching.

[0.68.9] - 2018-05-31
---------------------

* Increased character limit from 20 to 255 for field title in EnterpriseCustomerCatalog model
* Reorder list display for EnterpriseCustomerCatalogAdmin
* Add sorting order for EnterpriseCustomerCatalogAdmin

[0.68.8] - 2018-05-30
---------------------

* Mark ECU as inactive internally if SAPSF says the ECU is inactive on their side.

[0.68.7] - 2018-05-24
---------------------

* Admin tooling enterprise customer reporting configuration enhancement - Order by Enterprise Customer Name.

[0.68.6] - 2018-05-22
---------------------

* Update DSC to show notification interstitial communicating to enterprise learner they are leaving company's site.

[0.68.5] - 2018-05-17
---------------------

* Configuration to show/hide original price on enterprise course landing page.

[0.68.4] - 2018-05-16
---------------------

* Remove constraints on the reporting config.

[0.68.3] - 2018-05-11
---------------------

* Update enrollment api authorization to check group permissions.

[0.68.2] - 2018-05-10
---------------------

* Dropped sap_success_factors_historicalsapsuccessfactorsenterprisecus80ad table.

[0.68.1] - 2018-05-09
---------------------

* Add `json` report type.

[0.68.0] - 2018-05-09
---------------------

* Allow reporting configs to work for arbitrary data and report types.

[0.67.8] - 2018-05-04
---------------------

* Added ordering to resolve warnings of probable invalid pagination data.

[0.67.7] - 2018-04-23
---------------------

* Update the messages when an enterprise learner leave an organization.

[0.67.6] - 2018-04-20
---------------------

* Update user session when they become an Enterprise learner.

[0.67.5] - 2018-04-18
---------------------

* Added ability to specify data sharing consent wording on a per enterprise basis.

[0.67.4] - 2018-04-12
---------------------

* Add configuration to allow replacing potentially sensitive SSO usernames.

[0.67.3] - 2018-04-05
---------------------

* Improved integrated channel logging.

[0.67.2] - 2018-04-05
---------------------

* Fix the enterprise manage learner django admin tool is loading correctly for chrome users.

[0.67.1] - 2018-04-04
---------------------

* Integrated channel refactoring cleanup.

[0.67.0] - 2018-03-26
---------------------

* Refactored integrated channel code to allow for greater flexibility when transmitting content metadata.

[0.66.2] - 2018-03-26
---------------------

* Update isort version and sort imports after making consent and integrated_channels first party apps.

[0.66.1] - 2018-03-23
---------------------

* Temporarily disable linked learners list on manage learners Django admin view until paging can be added.

[0.66.0] - 2018-03-05
---------------------

* Add EnterpriseCustomerCatalog course detail endpoint.

[0.65.8] - 2018-02-23
---------------------

* Add "Enrollment Closed" in course title if the course is no longer open for enrollment.

[0.65.7] - 2018-02-14
---------------------

* Support multiple emails in EnterpriseCustomerReportingConfiguration.
* Only require email(s) in EnterpriseCustomerReportingConfiguration if the selected delivery method is email.

[0.65.6] - 2018-02-13
---------------------

* Remove the renderer.py file.

[0.65.5] - 2018-02-13
---------------------

* Add functionality in enterprise django admin for transmitting courses metadata related to a specific enterprise.

[0.65.4] - 2018-02-09
---------------------

* Indicate when a course is no longer open for enrollment by updating course title for transmit courses metadata.

[0.65.3] - 2018-02-06
---------------------

* Decreased SuccessFactors course metadata chunk size from 1000 to 500, per SAP's recommendation.

[0.65.2] - 2018-02-05
---------------------

* Updated the "Data Sharing Policy" language.

[0.65.1] - 2018-02-02
---------------------

* Provide an option for enterprise to pull enterprise catalog API in XML format not just JSON.

[0.65.0] - 2018-01-30
---------------------

* Add migration for removing old password fields from the database.

[0.64.0] - 2018-01-29
---------------------

* Removed code references to old password fields.

[0.63.0] - 2018-01-25
---------------------

* Improved handling of password fields on database models.

[0.62.0] - 2018-01-18
---------------------

* Exclude credit course mode option from course enrollment page.

[0.61.6] - 2018-01-18
---------------------

* Group Name, Active, Site, and Logo together.
* Rename "Provider id" form label to "Identity Provider"
* Rename "Entitlement id" form label to "Seat Entitlement"
* Rename "Coupon URL" form label to "Seat Entitlement URL"
* Add a "View details" hyperlink next to identity provider drop-down.
* Add a "Create a new catalog" link under the Catalog drop-down.
* Add a "View details" hyperlink next to catalog field, if catalog is selected.
* Add a "Create a new identity provider" link under the Identity Provider drop-down.

[0.61.5] - 2018-01-18
---------------------

* Include start date in all course runs title when pushing to Integrated Channels.

[0.61.4] - 2018-01-12
---------------------

* Add localized currency to enterprise landing page.

[0.61.3] - 2018-01-11
---------------------

* Fix enterprise logo stretching issue in enterprise sidebar on course/program enrollment pages.

[0.61.2] - 2018-01-09
---------------------

* Add missing migrations for sap_success_factors and degreed.

[0.61.1] - 2018-01-09
---------------------

* Update django admin list view for enterprise customer model.

[0.61.0] - 2018-01-09
---------------------

* SuccessFactors Admin Update: Enterprise Customer Configuration.

[0.60.0] - 2018-01-03
---------------------

* Add sftp configuration options for EnterpriseCustomerReportingConfiguration.

[0.59.0] - 2017-12-28
---------------------

* Add check for active companies when getting list of channels

[0.58.0] - 2017-12-22
---------------------

* Add save_enterprise_customer_users command.

[0.57.0] - 2017-12-21
---------------------

* Remove references to SSO IdP config drop_existing_session flag.

[0.56.5] - 2017-12-20
---------------------

* Fix templates to use new bootstrap bundle library.

[0.56.4] - 2017-12-19
---------------------

* Fix syntax error in template-embedded Javascript.

[0.56.3] - 2017-12-14
---------------------

* Make sure root url has a fallback for proxy enrollment email links.

[0.56.2] - 2017-12-13
---------------------

* Add course_enrollments API endpoint to swagger specification.

[0.56.1] - 2017-12-13
---------------------

* Add publish_audit_enrollment_url flag to EnterpriseCustomerCatalog.

[0.56.0] - 2017-12-13
---------------------

* Update create_enterprise_course_enrollment command.

[0.55.7] - 2017-12-13
---------------------

* Ensure that proxy enrollment email links trigger SSO.

[0.55.6] - 2017-12-12
---------------------

* Check site configuration for from email address first

[0.55.5] - 2017-12-11
---------------------

* Added course start date to title string for instructor-led courses

[0.55.4] - 2017-12-06
---------------------

* Redirect to embargo restriction message page if user is blocked from accessing course.

[0.55.3] - 2017-12-05
---------------------

* Add integrated channel configuration info to course metadata push task logging.

[0.55.2] - 2017-12-04
---------------------

* Include additional context for learner data transmission job exceptions.

[0.55.1] - 2017-11-30
---------------------

* Track enterprise course enrollment events.

[0.55.0] - 2017-11-29
---------------------

* Add Degreed as new integrated channel.

[0.54.1] - 2017-11-29
---------------------

* Increase font size on data sharing consent page.

[0.54.0] - 2017-11-28
---------------------

* Introduce the bulk enrollment/upgrade api endpoint for Enterprise Customers.

[0.53.19] - 2017-11-28
----------------------

* Do not change EnterpriseCustomerReportingConfiguration.password on update.

[0.53.18] - 2017-11-28
----------------------

* Add Identity Provider's ID to enterprise customer API response.

[0.53.17] - 2017-11-27
----------------------

* Remove inaccurate landing page audit track language.

[0.53.16] - 2017-11-22
----------------------

* Use LMS_INTERNAL_ROOT_URL instead of LMS_ROOT_URL for API base.

[0.53.15] - 2017-11-16
----------------------

* Use the cryptography package instead of the unmaintained pycrypto.

[0.53.14] - 2017-11-14
----------------------

* Link learner to enterprise customer directly using "tpa_hint" URL parameter.

[0.53.13] - 2017-11-14
----------------------

* Update DSC policy to match legal requirements.

[0.53.12] - 2017-11-09
----------------------

* Remove "Discount provided by..." text on the program landing page.

[0.53.11] - 2017-11-06
----------------------

* Removing SAP_USE_ENTERPRISE_ENROLLMENT_PAGE switch via django waffle and use landing page URL instead of track selection page.

[0.53.10] - 2017-11-02
----------------------

* Move data sharing policy to its own partial to improve theming of the data sharing consent page

[0.53.9] - 2017-11-02
---------------------

* Apply appropriate content filtering to the EnterpriseCustomerCatalog detail endpoints.

[0.53.8] - 2017-11-02
---------------------

* Show generic info message on enterprise course enrollment page.

[0.53.7] - 2017-10-30
---------------------

* Added inline admin form to EnterpriseCustomer admin for EnterpriseCustomerCatalog.

[0.53.6] - 2017-10-30
---------------------

* Fix error for empty course start date on DSC page.

[0.53.5] - 2017-10-26
---------------------

* Fetch catalog courses in large chunks to avoid API limit.

[0.53.4] - 2017-10-26
---------------------

* Preserve catalog querystring on declining DSC.

[0.53.3] - 2017-10-26
---------------------

* Fixing logo size on themed enterprise pages

[0.53.2] - 2017-10-24
---------------------

* Remove unused dependency on django-extensions

[0.53.1] - 2017-10-24
---------------------

* Fix alteration in querystring parameters for decorator "enterprise_login_required".

[0.53.0] - 2017-10-24
---------------------

* Get rid of the `EnterpriseIntegratedChannel` model and any other related but unused code.

[0.52.10] - 2017-10-23
----------------------

* Fix migration issue for `enabled-course-modes` field of EnterpriseCustomerCatalog

[0.52.9] - 2017-10-20
---------------------

* Update the call level to enrollment uls from EnterpriseCustomer to EnterpriseCustomerCatalog.

[0.52.8] - 2017-10-20
---------------------

* Update EnterpriseApiClient.get_enterprise_courses to account for EnterpriseCustomerCatalogs.

[0.52.7] - 2017-10-20
---------------------

* Update course enrollment view for enterprise enabled course modes.

[0.52.6] - 2017-10-19
---------------------

* Update the EnterpriseCustomerCatalog migration.


[0.52.5] - 2017-10-19
---------------------

* Add EnterpriseCustomerCatalog UUID as query parameter "catalog" in enterprise course and program enrollment URL's.

[0.52.4] - 2017-10-18
---------------------

* Upgrade django-simple-history to 1.9.0. Add needed migrations.

[0.52.3] - 2017-10-18
---------------------

* Introducing EnterpriseCustomerReportingConfig model for enterprise_reporting.

[0.52.2] - 2017-10-18
---------------------

* If a course is unenrollable, the program and course enrollment landing pages will display only a subset of information.

[0.52.1] - 2017-10-15
---------------------

* Change a log level from `error` to `info` in our LMS API Client, as it wasn't really an error.

[0.52.0] - 2017-10-14
---------------------

* Implement a direct-audit-enrollment pathway for course enrollment.
* Implement a RouterView that the enrollment URLs have to go through before redirection to a downstream view.

[0.51.5] - 2017-10-11
---------------------

* Added enabled_course_modes JSONField to EnterpriseCustomerCatalog model

[0.51.4] - 2017-10-11
---------------------

* Added UTM parameters to marketing, track selection, and course/program enrollment URLs returned by Enterprise API.

[0.51.3] - 2017-10-10
---------------------

* Fix bug related to EnterpriseCustomer creation form introduced with 0.51.0.

[0.51.2] - 2017-10-10
---------------------

* Modify EnterpriseCustomer.catalog_contains_course to check EnterpriseCustomerCatalogs.

[0.51.1] - 2017-10-06
---------------------

* Refactor user-facing DSC view's logic.

[0.51.0] - 2017-10-05
---------------------

* Make discovery-service lookups site-aware

[0.50.1] - 2017-10-03
---------------------

* Improved robustness for `force_fresh_session` decorator in conjunction with `enterprise_login_required`
* Consciously avoid attempting to sync back details for SAPSF users who aren't linked via SSO

[0.50.0] - 2017-10-03
---------------------

* Add contains_content_items endpoint to EnterpriseCustomerViewSet and EnterpriseCustomerCatalogViewSet.

[0.49.0] - 2017-10-02
---------------------

* Rewrite all of our CSS in SASS/SCSS.
* Use Bootstrap for our modals.
* Fix existing course modal UI issues using Bootstrap & SASS/SCSS.

[0.48.2] - 2017-09-29
---------------------

* Step 2 in making enrollment email template linked to enterprise. Remove site from model. No migration.

[0.48.1] - 2017-09-25
---------------------

* Step 1 in making enrollment email template linked to enterprise. Make 'site' nullable, add 'enterprise_customer'.


[0.48.0] - 2017-09-25
---------------------

* Add extra details to the program enrollment landing page.

[0.47.1] - 2017-09-25
---------------------

* Add proper permissions/filtering schemes for all of our endpoints.

[0.47.0] - 2017-09-21
---------------------

* Step 3 in safe deployment of removing old consent models: make migrations to delete the outstanding fields/models.

[0.46.8] - 2017-09-21
---------------------

* Step 2 in safe deployment of removing old consent models: remove `require_account_level_consent`, but no migration.

[0.46.7] - 2017-09-21
---------------------

* Step 1 in safe deployment of removing old consent models: make `require_account_level_consent` nullable.

[0.46.6] - 2017-09-21
---------------------

* Added some log messages to trace possible 404 issue.

[0.46.5] - 2017-09-21
---------------------

* Remove old account-level consent features as well as consent from EnterpriseCourseEnrollment.

[0.46.4] - 2017-09-20
---------------------

* Abstract away usage of `configuration_helpers`.

[0.46.3] - 2017-09-19
---------------------

* Make bulk enrollment emails more intelligent

[0.46.2] - 2017-09-19
---------------------

* Add exception handling for transmit course metadata task.

[0.46.1] - 2017-09-18
---------------------

* Remove the `auth-user` endpoint completely.

[0.46.0] - 2017-09-15
---------------------

* Allow multi-course enrollment for enterprise users in admin.

[0.45.0] - 2017-09-14
---------------------

* Modified enterprise-learner API endpoint to include the new DataSharingConsent model data.

[0.44.0] - 2017-09-08
---------------------

* Added MVP version of the Programs Enrollment Landing Page.

[0.43.5] - 2017-09-08
---------------------

* Wrapped API error handling into the clients themselves.

[0.43.4] - 2017-09-07
---------------------

* Removed the text if there is no discount on the course enrollment landing page.

[0.43.3] - 2017-09-06
---------------------

* Ensure that segment is loaded and firing page events for all user facing enterprise views.

[0.43.2] - 2017-09-06
---------------------

* Display the enterprise discounted text on the course enrollment landing page.

[0.43.1] - 2017-09-05
---------------------

* Remove support for writing consent_granted in enterprise-course-enrollment api.

[0.43.0] - 2017-08-31
---------------------

* Add architecture for program-scoped data sharing consent.

[0.42.0] - 2017-08-24
---------------------

* Do not create baskets and orders for audit enrollments.

[0.41.0] - 2017-08-24
---------------------

* Migrate the codebase to the new `consent.models.DataSharingConsent` model for when dealing with consent.

[0.40.7] - 2017-08-23
---------------------

* Fix bug causing 500 error on course enrollment page when the course does not have a course image configured.

[0.40.6] - 2017-08-23
---------------------

* Update Consent API to use Discovery worker user for auth, rather than request user.

[0.40.5] - 2017-08-23
---------------------

* Update SAP course export to use enterprise courses API.

[0.40.4] - 2017-08-23
---------------------

* Fix 500 server error on enterprise course enrollment page.

[0.40.3] - 2017-08-21
---------------------

* Change landing page course modal to use discovery api for populating course details.

[0.40.2] - 2017-08-16
---------------------

* Increase capability and compatibility of Consent API.

[0.40.1] - 2017-08-11
---------------------

* Add new unified DataSharingConsent model to the `consent` app.

[0.40.0] - 2017-08-08
---------------------

* Add Enterprise API Gateway for new Enterprise Catalogs and Programs endpoints.
* Add /enterprise/api/v1/enterprise-catalogs/ endpoint.
* Add /enterprise/api/v1/enterprise-catalogs/{uuid}/ endpoint.
* Add /enterprise/api/v1/programs/{uuid}/ endpoint.

[0.39.9] - 2017-08-08
---------------------

* Added management command "create_enterprise_course_enrollments" for missing enterprise course enrollments.

[0.39.8] - 2017-08-04
---------------------

* Fixed session reset decorator bug.

[0.39.7] - 2017-08-04
---------------------

* Make whether Enterprise Customers get data for audit track enrollments configurable.

[0.39.6] - 2017-08-02
---------------------

* Fixed the text cutoff in the bottom of the course info overlay.

[0.39.5] - 2017-08-02
---------------------

* Only send one completion status per enrollment for SAP SuccessFactors.

[0.39.4] - 2017-08-01
---------------------

* Create Audit enrollment in E-Commerce system when user enrolls in the audit mode in enterprise landing page.

[0.39.3] - 2017-07-28
---------------------

* Remove Macro use from swagger api config as it is not supported by AWS.


[0.39.2] - 2017-07-27
---------------------

* Introduce new endpoint to the Enterprise API to query for courses by enterprise id.

[0.39.1] - 2017-07-27
---------------------

* Ensure catalog courses API endpoint users are associated with an EnterpriseCustomer.

[0.39.0] - 2017-07-24
---------------------

* Officially include Consent application by ensuring it is installable.

[0.38.7] - 2017-07-22
---------------------

* Add a new Consent application.
* Add initial implementation of a generic Consent API.

[0.38.6] - 2017-07-21
---------------------

* Remove SSO-related consent capabilities

[0.38.5] - 2017-07-19
---------------------

* Add page_size in querystring and data mapping template to fix "next" and "previous" urls in API response.

[0.38.4] - 2017-07-18
---------------------

* Fix DSC Policy Language Needs

[0.38.3] - 2017-07-14
---------------------

* Fix dependency installation process in setup.py.

[0.38.2] - 2017-07-14
---------------------

* Add consent declined message to course enrollment landing page.

[0.38.1] - 2017-07-13
---------------------

* Remove requirement on too-new django-simple-history version
* Require slightly older django-config-models version

[0.38.0] - 2017-07-11
---------------------

* Move to edx-platform release-focused testing
* Add Django 1.11 support in Hawthorn testing branch

[0.37.1] - 2017-07-11
---------------------

* Update Enterprise landing page styling/language

[0.37.0] - 2017-07-06
---------------------

* Update enterprise catalog api endpoint so that api returns paginated catalogs.

[0.36.11] - 2017-06-29
----------------------

* Update DSC page language.

[0.36.10] - 2017-06-29
----------------------

* Introducing SAP_USE_ENTERPRISE_ENROLLMENT_PAGE switch via django waffle.

[0.36.9] - 2017-06-28
---------------------

* Refactor of automatic session termination logic.

[0.36.8] - 2017-06-28
---------------------

* Enforce data sharing consent at login for SSO users only if data sharing consent is requested at login.

[0.36.7] - 2017-06-25
---------------------

* UI tweaks to the enterprise landing page and course overview modal.

[0.36.6] - 2017-06-25
---------------------

* Disable atomic transactions for CourseEnrollmentView to ensure that new EnterpriseCustomerUser records are saved to
  the database in time for ecommerce API calls.


[0.36.5] - 2017-06-23
---------------------

* Apply automatic session termination logic to enterprise landing page based on enterprise customer configuration.

[0.36.4] - 2017-06-21
---------------------

* Sort course modes in landing page.


[0.36.3] - 2017-06-21
---------------------

* Fix for being unable to create course catalog clients due to upstream removal of the library.

[0.36.2] - 2017-06-21
---------------------

* Add the ability to pass limit, offset and page_size parameters to enterprise catalog courses.


[0.36.1] - 2017-06-20
---------------------

* Properly bump PyPI to latest changes from v0.36.0.


[0.36.0] - 2017-06-20
---------------------

* Migrate from old, monolithic python-social-auth to latest, split version.
* Rework the NotConnectedToOpenEdX exception to be just one, and to say which method/dependency is missing.


[0.35.2] - 2017-06-20
---------------------

* Fix Next and Previous page urls for enterprise catalog courses.


[0.35.1] - 2017-06-15
---------------------

* Displayed course run price with entitlement on landing page and course information overlay


[0.35.0] - 2017-06-15
---------------------

* Allow account-level data sharing consent in a course-specific context


[0.34.7] - 2017-06-14
---------------------

* Enable "Continue" button flows on enterprise landing page


[0.34.6] - 2017-06-14
---------------------

* Fixed layout of data sharing consent decline modal on mobile view


[0.34.5] - 2017-06-09
---------------------

* Add Django 1.10 support back


[0.34.4] - 2017-06-09
---------------------

* Added course information overlay


[0.34.3] - 2017-06-07
---------------------

* Make enterprise landing page url available in the enterprise api and SAP course export.


[0.34.2] - 2017-06-06
---------------------

* Fix UI issues (unexpected html escape) on enterprise landing page.


[0.34.1] - 2017-06-06
---------------------

* Bug fix for Data sharing consent pop up page.


[0.34.0] - 2017-06-05
---------------------

* Update data backing and behavior of enterprise landing page
* Fix template prioritization bug
* Fix URL rendering in enterprise login decorator


[0.33.24] - 2017-06-02
----------------------

* UI updates for data sharing consent page.


[0.33.23] - 2017-06-02
----------------------

* Fix a bug with unexpected image data in SAP course export job.


[0.33.22] - 2017-06-02
----------------------

* Add an `EnterpriseApiClient` method for getting enrollment data about a single user+course pair
* Add logic to enterprise landing page that redirects users to the course when already registered


[0.33.21] - 2017-06-01
----------------------

* UI updates for course mode selection in enterprise landing page.


[0.33.20] - 2017-05-23
----------------------

* Migrate from mako templates to django templates


[0.33.19] - 2017-05-18
----------------------

* Display account created/linked messages on enterprise landing page


[0.33.18] - 2017-05-17
----------------------

* Add Enable audit enrollment flag


[0.33.17] - 2017-05-16
----------------------

* Add django admin for enterprise course enrollment models


[0.33.16] - 2017-05-15
----------------------

* Bug fixes for SAP learner completion data passback.

[0.33.15] - 2017-05-10
----------------------

* Additional minor UI updates for enterprise landing page.


[0.33.14] - 2017-05-10
----------------------

* Add new externally managed consent option for enterprise customers.

[0.33.13] - 2017-05-09
----------------------

* Fix invalid API Gateway URIs


[0.33.12] - 2017-05-03
----------------------

* Add enterprise landing page


[0.33.11] - 2017-05-02
----------------------

* Add tpa hint if available for launchURLs for SAP Course metadata push.

[0.33.10] - 2017-05-02
----------------------

* Fix bug with inactivating SAP courses that are no longer in the catalog.


[0.33.9] - 2017-04-26
---------------------

* Fix enterprise logo validation message for max image size limit


[0.33.8] - 2017-04-26
---------------------

* Updated calls to get_edx_api_data as its signature has changed in openedx.


[0.33.7] - 2017-04-24
---------------------

* Redirect to login instead of raising Http404 if EnterpriseCustomer missing.
* Add confirmation_alert_prompt_warning to context of account-level consent view.


[0.33.6] - 2017-04-21
---------------------

* Increase max size limit for enterprise logo


[0.33.5] - 2017-04-20
---------------------

* Added vertical hanging indent mode to isort settings and adjusted current imports


[0.33.4] - 2017-04-18
---------------------

* Enforce login for course-specific data sharing consent views.


[0.33.3] - 2017-04-18
---------------------

* Fixed the CSS for the expand arrow in the data sharing consent page.


[0.33.2] - 2017-04-17
---------------------

* Update Data Sharing Consent message.


[0.33.1] - 2017-04-17
---------------------

* Order enterprise customers by name on enterprise customer django admin


[0.33.0] - 2017-04-11
---------------------

* Improve accounting for inactive courses for SAP course export.


[0.32.1] - 2017-04-06
---------------------

* Bug Fix: Added Handling for user enrollment to courses that do not have a start date.


[0.32.0] - 2017-04-06
---------------------

* Refine SAP course export parameters


[0.31.4] - 2017-04-05
---------------------

* Added missing migration file for recent string updates


[0.31.3] - 2017-04-04
---------------------

* Modified SAP completion status data to correctly indicate a failing grade to SAP systems.

[0.31.2] - 2017-04-03
---------------------

* Bugfix: Resolve IntegrityError getting raised while linking existing enterprise users when data sharing consent is
  disabled for the related enterprise.

[0.31.1] - 2017-03-31
---------------------

* Bugfix: Allow unlinking of enterprise learners with plus sign or certain other characters in email address.

[0.31.0] - 2017-03-30
---------------------

* Edited UI and error strings.

[0.30.0] - 2017-03-27
---------------------

* Fully implements sap_success_factors transmitters and client to communicate with the SAP SuccessFactors API,
  and to handle auditing and other business logic for both catalog and learner data calls.


[0.29.1] - 2017-03-27
---------------------

* Support for segment.io events on data sharing consent flow


[0.29.0] - 2017-03-23
---------------------

* Updates integrated_channels management command `transmit_learner_data` to support sending completion data for
  self-paced courses, and to use the Certificates API for instructor-paced courses.

[0.28.0] - 2017-03-23
---------------------

* New data sharing consent view supporting failure_url parameter


[0.27.6] - 2017-03-21
---------------------

* Removed OAuth2Authentication class from API viewset definitions


[0.27.5] - 2017-03-17
---------------------

* Updated api.yaml to resolve swagger configuration issues.


[0.27.4] - 2017-03-17
---------------------

* Allows enterprise enrollments to be made on servers that sit behind a load balancer.


[0.27.3] - 2017-03-16
---------------------
* Added integrated_channels management command to transmit courseware metadata to SAP SuccessFactors.

[0.27.2] - 2017-03-10
---------------------

* Added integrated_channels management command to transmit learner completion data to SAP SuccessFactors.

[0.27.1] - 2017-03-13
---------------------

* Added api.yaml and api-compact.yaml files to introduce api endpoints for catalog api-manager.


[0.27.0] - 2017-03-02
---------------------

* Added API endpoint for fetching catalogs and catalog courses.

[0.26.3] - 2017-03-02
---------------------

* Added integrated_channels to MANIFEST.in to properly include migrations for the new packages.

[0.26.2] - 2017-03-02
---------------------

* Fixed package listing in setup.py to avoid import errors when using as a library

[0.26.1] - 2017-02-28
---------------------

* Added support for retrieving access token from SAP SuccessFactors
* Added indicator in Sap SuccessFactors admin tool for checking the configuration's access to SuccessFactors.

[0.26.0] - 2017-02-28
---------------------

* Formally introducing new integrated_channels apps
* Adding new models and admin interfaces for integrated_channel and sap_success_factors

[0.25.0] - 2017-02-28
---------------------

* Refactor _enroll_users() method to pay down technical debt
* Improve admin messaging around enrollment actions

[0.24.0] - 2017-02-27
---------------------

* API for SSO pipeline is simplified to a single element.
* SSO users are linked to relevant Enterprise Customer when data sharing consent is disabled.

[0.23.2] - 2017-02-22
---------------------

* SSO users are not created as EnterpriseCustomerUsers until all consent requirements have been fulfilled.


[0.22.1] - 2017-02-20
---------------------

* Course Catalog API degrades gracefully in absence of Course Catalog service.


[0.22.0] - 2017-02-14
---------------------

* Added API endpoint for fetching entitlements available to an enterprise learner


[0.21.2] - 2017-02-07
---------------------

* Add id in EnterpriseCustomerUserSerializer fields


[0.21.0] - 2017-01-30
---------------------

* Add UI handling for course-specific data sharing consent


[0.20.0] - 2017-01-30
---------------------

* Add ability to select existing learners to be enrolled in courses from admin


[0.19.1] - 2017-01-30
---------------------

* Resolved conflicting urls for User API endpoint.


[0.19.0] - 2017-01-30
---------------------

* Added read-only enterprise API endpoint for IDAs.
* Moved utility functions from api.py to utils.py


[0.18.0] - 2017-01-27
---------------------

* Add the ability to notify manually-enrolled learners via email.


[0.17.0] - 2017-01-25
---------------------

* Add the EnterpriseCourseEnrollment model and related methods


[0.16.0] - 2017-01-25
---------------------

* Fix a bug preventing a course catalog from being unlinked from an EnterpriseCustomer


[0.15.0] - 2017-01-25
---------------------

* Enroll users in a program.


[0.14.0] - 2017-01-20
---------------------

* Added view of seat entitlements on enterprise admin screen


[0.13.0] - 2017-01-06
---------------------

* Dynamically fetch available course modes in the Manage learners admin


[0.12.0] - 2017-01-05
---------------------

* Create pending enrollment for users who don't yet have an account.


[0.11.0] - 2017-01-05
---------------------

* Added links from the Manage Learners admin panel to individual learners.


[0.10.0] - 2017-01-04
---------------------

* Added the ability to search the Manage Learners admin panel by username and email address.


[0.9.0] - 2016-12-29
--------------------

* In django admin page for enterprise customer added alphabetical ordering for
  catalog drop down and displayed catalog details link next to selected catalog.


[0.8.0] - 2016-12-08
--------------------

* added the branding information api methods to return the enterprise customer logo on the basis of provider_id or uuid.
* Updated the logo image validator to take an image of size maximum of 4kb.


[0.7.0] - 2016-12-07
--------------------

* Added a feature to enroll users in a course while linking them to an
  enterprise customer.


[0.6.0] - 2016-12-04
--------------------

* Fixed EnterpriseCustomer form to make Catalog field optional
* Added user bulk linking option
* Added Data Sharing Consent feature


[0.5.0] - 2016-11-28
--------------------

* Added checks to make sure enterprise customer and identity provider has one-to-one relation.
* Added a helper method to retrieve enterprise customer branding information


[0.4.1] - 2016-11-24
--------------------

* Fixed User.post_save handler causing initial migrations to fail


[0.4.0] - 2016-11-21
--------------------

* Set up logic to call course catalog API to retrieve catalog listing to attach to EnterpriseCustomer.


[0.3.1] - 2016-11-21
--------------------

* Fixed missing migration.


[0.3.0] - 2016-11-16
--------------------

Added
^^^^^

* Added Pending Enterprise Customer User model - keeps track of user email linked to Enterprise Customer, but not
  yet used by any user.
* Added custom "Manage Learners" admin view.

Technical features
^^^^^^^^^^^^^^^^^^

* Added sphinx-napoleon plugin to support rendering Google Style docstrings into documentation properly (i.e.
  make it recognize function arguments, returns etc.)
* Added translation files


[0.2.0] - 2016-11-15
--------------------

* Linked EnterpriseCustomer model to Identity Provider model


[0.1.2] - 2016-11-04
--------------------

* Linked EnterpriseCustomer model to django Site model


[0.1.1] - 2016-11-03
--------------------

* Enterprise Customer Branding Model and Django admin integration


[0.1.0] - 2016-10-13
--------------------

* First release on PyPI.
* Models and Django admin integration
