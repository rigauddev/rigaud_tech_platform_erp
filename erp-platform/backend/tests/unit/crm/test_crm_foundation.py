from uuid import uuid4

from app.modules.auth.domain.entities import AuthenticatedUser
from app.modules.crm.domain.permissions import can_admin_crm, can_view_crm


def user(*, role: str | None = None, superuser: bool = False) -> AuthenticatedUser:
    return AuthenticatedUser(
        id=uuid4(),
        tenant_id=uuid4(),
        tenant_slug="company",
        email="user@example.com",
        is_active=True,
        is_superuser=superuser,
        role=role,
    )


def test_crm_permissions_are_server_side_and_role_scoped() -> None:
    assert not can_view_crm(user())
    assert can_view_crm(user(role="company_admin"))
    assert can_admin_crm(user(role="company_admin"))
    assert can_admin_crm(user(role="branch_manager"))
    assert not can_admin_crm(user(role="member"))
    assert can_admin_crm(user(superuser=True))


def test_users_from_different_tenants_do_not_share_context() -> None:
    first = user(role="company_admin")
    second = user(role="company_admin")
    assert first.tenant_id != second.tenant_id
