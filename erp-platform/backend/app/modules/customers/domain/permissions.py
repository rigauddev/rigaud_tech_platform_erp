from app.modules.auth.domain.entities import AuthenticatedUser


def can_read_customers(user: AuthenticatedUser) -> bool:
    return user.is_superuser or user.is_active


def can_manage_customers(user: AuthenticatedUser) -> bool:
    return user.is_superuser or user.role in {"company_admin", "branch_manager"}
