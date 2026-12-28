from app.modules.auth.domain.entities import AuthenticatedUser

CRM_VIEW_PERMISSION = "crm.view"
CRM_ADMIN_PERMISSION = "crm.admin"


def can_view_crm(user: AuthenticatedUser) -> bool:
    return (
        user.is_superuser
        or user.role in {"company_admin", "branch_manager"}
        or CRM_VIEW_PERMISSION in _permissions(user)
    )


def can_admin_crm(user: AuthenticatedUser) -> bool:
    return (
        user.is_superuser
        or user.role in {"company_admin", "branch_manager"}
        or CRM_ADMIN_PERMISSION in _permissions(user)
    )


def _permissions(user: AuthenticatedUser) -> set[str]:
    # AuthenticatedUser currently does not expose persisted permissions. Role
    # checks remain the effective server-side policy until central RBAC exists.
    return set()
