"""
Waffle toggles for enterprise features within the LMS.
"""

from edx_toggles.toggles import WaffleFlag

ENTERPRISE_NAMESPACE = 'enterprise'
ENTERPRISE_LOG_PREFIX = 'Enterprise: '

# .. toggle_name: enterprise.TOP_DOWN_ASSIGNMENT_REAL_TIME_LCM
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Enables top-down assignment
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2023-09-15
TOP_DOWN_ASSIGNMENT_REAL_TIME_LCM = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.top_down_assignment_real_time_lcm',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.feature_prequery_search_suggestions
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Enables prequery search suggestions
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2024-01-31
FEATURE_PREQUERY_SEARCH_SUGGESTIONS = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.feature_prequery_search_suggestions',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)


# .. toggle_name: enterprise.enterprise_customer_support_tool
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Enables the enterprise customer support tool
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2024-07-17
ENTERPRISE_CUSTOMER_SUPPORT_TOOL = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.enterprise_customer_support_tool',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.enterprise_learner_bff_enabled
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Enables the enterprise learner BFF
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2024-12-16
ENTERPRISE_LEARNER_BFF_ENABLED = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.learner_bff_enabled',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.admin_portal_learner_profile_view_enabled
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Enables an admin to view a learner's profile
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2025-02-12
ADMIN_PORTAL_LEARNER_PROFILE_VIEW_ENABLED = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.admin_portal_learner_profile_view_enabled',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.catalog_query_search_filters_enabled
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Enables filtering search results by catalog queries vs. enterprise-specific attributes.
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2025-03-02
CATALOG_QUERY_SEARCH_FILTERS_ENABLED = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.catalog_query_search_filters_enabled',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.enterprise_admin_onboarding
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Enables the admin onboarding tour on the admin-portal.
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2025-05-12
ENTERPRISE_ADMIN_ONBOARDING = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.enterprise_admin_onboarding',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.edit_highlights_enabled
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Enables the Edit Highlights experience.
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2025-07-21
EDIT_HIGHLIGHTS_ENABLED = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.edit_highlights_enabled',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.ai_pathways_operator_enabled
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Enables specific learners the ability to use the Xpert Platform API in production
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2026-04-28
AI_PATHWAYS_OPERATOR_ENABLED = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.ai_pathways_operator_enabled',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.use_algolia_index_v2
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Use the v2 Algolia index for enterprise search
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2026-06-30
USE_ALGOLIA_INDEX_V2 = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.use_algolia_index_v2',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.personalized_search_enabled
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Shows the Personalized Search (chat) tab in the enterprise learner portal for the
#   learners it is enabled for. The enterprise-access endpoints behind the tab have their own flag.
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2026-11-03
PERSONALIZED_SEARCH_ENABLED = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.personalized_search_enabled',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.multi_plan_funding_enabled
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: Shows the multi-plan learner credit funding UI in the enterprise admin portal (the Spent
#   table's "Funded From" column and the Settings > Multi-plan funding tab). The Settings tab also requires the
#   customer's enable_multi_plan_funding to be on (set by ECS in the enterprise-access Django admin). Backend
#   multi-plan funding has its own gates in enterprise-access: the enterprise_access.multi_plan_funding switch
#   and each customer's enable_multi_plan_funding setting.
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2026-11-24
MULTI_PLAN_FUNDING_ENABLED = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.multi_plan_funding_enabled',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.show_failed_self_paced_runs_as_completed
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: On the enterprise learner portal dashboard, shows an open self-paced course run as Completed
#   once a learner in a certificate mode has submitted every graded problem, no content is left to release, and
#   their grade is below passing. Turning it off shows these runs as In Progress again on the next dashboard load.
# .. toggle_use_cases: open_edx
# .. toggle_creation_date: 2026-11-18
# .. toggle_tickets: ENT-12540
SHOW_FAILED_SELF_PACED_RUNS_AS_COMPLETED = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.show_failed_self_paced_runs_as_completed',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)

# .. toggle_name: enterprise.retirement_receivers_v2
# .. toggle_implementation: WaffleFlag
# .. toggle_default: False
# .. toggle_description: When on, the USER_RETIRE_LMS_CRITICAL receivers delete the retiring learner's pending
#   learner and admin invites (and their history), matched on the ``original_email`` the LMS sends. When off,
#   the previous behaviour is kept. Acts as the kill switch for the learner retirement changes.
# .. toggle_use_cases: temporary
# .. toggle_creation_date: 2026-11-25
# .. toggle_target_removal_date: 2027-03-01
RETIREMENT_RECEIVERS_V2 = WaffleFlag(
    f'{ENTERPRISE_NAMESPACE}.retirement_receivers_v2',
    __name__,
    ENTERPRISE_LOG_PREFIX,
)


def top_down_assignment_real_time_lcm():
    """
    Returns whether top-down assignment and real time LCM feature flag is enabled.
    """
    return TOP_DOWN_ASSIGNMENT_REAL_TIME_LCM.is_enabled()


def feature_prequery_search_suggestions():
    """
    Returns whether the prequery search suggestion feature flag is enabled.
    """
    return FEATURE_PREQUERY_SEARCH_SUGGESTIONS.is_enabled()


def enterprise_customer_support_tool():
    """
    Returns whether the enterprise customer support tool is enabled.
    """
    return ENTERPRISE_CUSTOMER_SUPPORT_TOOL.is_enabled()


def enterprise_learner_bff_enabled():
    """
    Returns whether the enterprise learner BFF is enabled.
    """
    return ENTERPRISE_LEARNER_BFF_ENABLED.is_enabled()


def admin_portal_learner_profile_view_enabled():
    """
    Returns whether the learner profile view in admin portal is enabled.
    """
    return ADMIN_PORTAL_LEARNER_PROFILE_VIEW_ENABLED.is_enabled()


def catalog_query_search_filters_enabled():
    """
    Returns whether the catalog query search filters feature flag is enabled.
    """
    return CATALOG_QUERY_SEARCH_FILTERS_ENABLED.is_enabled()


def enterprise_admin_onboarding_enabled():
    """
    Returns whether the admin onboarding feature flag is enabled.
    """
    return ENTERPRISE_ADMIN_ONBOARDING.is_enabled()


def enterprise_edit_highlights_enabled():
    """
    Returns whether the edit highlights feature flag is enabled.
    """
    return EDIT_HIGHLIGHTS_ENABLED.is_enabled()


def enterprise_ai_pathways_operator_enabled():
    """
    Returns whether the AI pathways operator feature flag is enabled.
    """
    return AI_PATHWAYS_OPERATOR_ENABLED.is_enabled()


def use_algolia_index_v2():
    """
    Returns whether the v2 Algolia index should be used.
    """
    return USE_ALGOLIA_INDEX_V2.is_enabled()


def enterprise_personalized_search_enabled():
    """
    Returns whether the Personalized Search feature flag is enabled.
    """
    return PERSONALIZED_SEARCH_ENABLED.is_enabled()


def enterprise_multi_plan_funding_enabled():
    """
    Returns whether the multi-plan learner credit funding admin portal UI feature flag is enabled.
    """
    return MULTI_PLAN_FUNDING_ENABLED.is_enabled()


def show_failed_self_paced_runs_as_completed():
    """
    Returns whether the learner portal shows a failed, still open self-paced course run as Completed.
    """
    return SHOW_FAILED_SELF_PACED_RUNS_AS_COMPLETED.is_enabled()


def enterprise_features():
    """
    Returns a dict of enterprise Waffle-based feature flags.
    """
    return {
        'top_down_assignment_real_time_lcm': top_down_assignment_real_time_lcm(),
        'feature_prequery_search_suggestions': feature_prequery_search_suggestions(),
        'enterprise_customer_support_tool': enterprise_customer_support_tool(),
        'enterprise_learner_bff_enabled': enterprise_learner_bff_enabled(),
        'admin_portal_learner_profile_view_enabled': admin_portal_learner_profile_view_enabled(),
        'catalog_query_search_filters_enabled': catalog_query_search_filters_enabled(),
        'enterprise_admin_onboarding_enabled': enterprise_admin_onboarding_enabled(),
        'enterprise_edit_highlights_enabled': enterprise_edit_highlights_enabled(),
        'enterprise_ai_pathways_operator_enabled': enterprise_ai_pathways_operator_enabled(),
        'use_algolia_index_v2': use_algolia_index_v2(),
        'enterprise_personalized_search_enabled': enterprise_personalized_search_enabled(),
        'enterprise_multi_plan_funding_enabled': enterprise_multi_plan_funding_enabled(),
    }
