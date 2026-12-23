from uuid import uuid4

import pytest

from app.modules.auth.domain.entities import AuthenticatedUser
from app.modules.customers.application.validators import normalize_document, normalize_email
from app.modules.customers.domain.exceptions import CustomerInvalidDataError
from app.modules.customers.domain.permissions import can_manage_customers, can_read_customers


def user(*, role: str | None = None, active: bool = True, superuser: bool = False):
    return AuthenticatedUser(
        id=uuid4(),
        tenant_id=uuid4(),
        tenant_slug="company",
        email="user@example.com",
        is_active=active,
        is_superuser=superuser,
        role=role,
    )


def test_customer_normalization_is_stable() -> None:
    assert normalize_document("12.345.678/0001-90") == "12345678000190"
    assert normalize_email(" User@Example.COM ") == "user@example.com"


def test_customer_permissions() -> None:
    assert can_read_customers(user())
    assert can_manage_customers(user(role="company_admin"))
    assert can_manage_customers(user(role="branch_manager"))
    assert not can_manage_customers(user(role="member"))
    assert not can_read_customers(user(active=False))


@pytest.mark.parametrize("document", ["123", "123456789012"])
def test_invalid_document_is_rejected(document: str) -> None:
    with pytest.raises(CustomerInvalidDataError):
        normalize_document(document)
