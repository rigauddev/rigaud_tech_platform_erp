from datetime import UTC, datetime, time
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.core.config import settings
from app.modules.auth.infrastructure.models import AuthUserModel
from app.modules.companies.infrastructure.models import CompanyMembershipModel
from app.modules.support.application.service import SupportService
from app.modules.support.domain.business_hours import (
    active_business_minutes,
    add_business_minutes,
)
from app.modules.support.domain.permissions import (
    BUSINESS_APPROVER,
    BUSINESS_REQUESTER,
    INDIVIDUAL,
    SUPPORT_AGENT,
    SUPPORT_BOOTSTRAP_ROLE,
    SUPPORT_LEAD,
    SupportActor,
)
from app.modules.support.infrastructure.models import (
    SupportAccountMembershipModel,
    SupportCategoryModel,
    SupportCustomerAccountModel,
    SupportEquipmentModel,
    SupportEstimateModel,
    SupportMessageModel,
    SupportTicketModel,
)
from app.modules.support.infrastructure.repository import SQLAlchemySupportRepository
from app.modules.support.presentation.dependencies import require_support_service_tenant
from app.modules.support.presentation.schemas import TicketCreateInput


class FakeSession:
    def __init__(self) -> None:
        self.added = []

    def add(self, entity) -> None:
        self.added.append(entity)

    def add_all(self, entities) -> None:
        self.added.extend(entities)

    async def commit(self) -> None:
        return None

    async def refresh(self, entity) -> None:
        return None


class FakeRepository:
    def __init__(self, *, first_by_model=None, lists=None) -> None:
        self.session = FakeSession()
        self.first_by_model = first_by_model or {}
        self.lists = lists or {}
        self.first_calls = []
        self.list_calls = []
        self.company_candidates = []
        self.company_search_calls = []

    async def first(self, model, tenant_id, **kwargs):
        self.first_calls.append((model, tenant_id, kwargs))
        value = self.first_by_model.get(model)
        if callable(value):
            return value(**kwargs)
        return value

    async def list(self, model, tenant_id, **kwargs):
        self.list_calls.append((model, tenant_id, kwargs))
        return self.lists.get(model, [])

    async def commit(self):
        await self.session.commit()

    async def search_company_candidates(self, service_tenant_id, search):
        self.company_search_calls.append((service_tenant_id, search))
        return self.company_candidates


def _individual(account_id=None, identity_id=None):
    return SupportActor(
        kind="support_individual",
        actor_id=identity_id or uuid4(),
        role=INDIVIDUAL,
        customer_account_id=account_id or uuid4(),
    )


@pytest.mark.asyncio
async def test_ticket_read_requires_server_account_and_requester_scope():
    tenant_id, account_id = uuid4(), uuid4()
    actor = _individual(account_id=account_id)
    ticket = SimpleNamespace(
        id=uuid4(),
        customer_account_id=uuid4(),
        requester_identity_id=actor.actor_id,
        requester_erp_user_id=None,
        assigned_to_user_id=None,
    )
    repository = FakeRepository(first_by_model={SupportTicketModel: ticket})
    service = SupportService(repository, tenant_id)

    with pytest.raises(HTTPException) as error:
        await service._ticket(actor, ticket.id)

    assert error.value.status_code == 404
    _, scoped_tenant, filters = repository.first_calls[0]
    assert scoped_tenant == tenant_id
    assert filters["customer_account_id"] == account_id
    assert filters["entity_id"] == ticket.id


@pytest.mark.asyncio
async def test_ticket_creation_derives_tenant_and_account_from_authenticated_actor():
    tenant_id, account_id = uuid4(), uuid4()
    category_id = uuid4()
    actor = _individual(account_id=account_id)
    account = SimpleNamespace(id=account_id, is_active=True)
    category = SimpleNamespace(id=category_id, is_active=True)
    repository = FakeRepository(
        first_by_model={
            SupportCustomerAccountModel: account,
            SupportCategoryModel: category,
        }
    )
    service = SupportService(repository, tenant_id)

    ticket = await service.create_ticket(
        actor,
        {
            "category_id": category_id,
            "title": "Erro ao entrar",
            "description": "A tela de login apresenta erro.",
            "priority": "HIGH",
            "impact": None,
            "system_area": "AUTH",
            "equipment_id": None,
            "customer_account_id": uuid4(),
            "tenant_id": uuid4(),
        },
    )

    assert ticket.tenant_id == tenant_id
    assert ticket.customer_account_id == account_id
    assert ticket.requester_identity_id == actor.actor_id
    assert ticket.requester_erp_user_id is None
    assert ticket.assigned_to_user_id is None


def test_ticket_input_rejects_client_supplied_tenant_or_account():
    with pytest.raises(ValidationError):
        TicketCreateInput.model_validate(
            {
                "category_id": str(uuid4()),
                "title": "A",
                "description": "B",
                "priority": "NORMAL",
                "tenant_id": str(uuid4()),
                "customer_account_id": str(uuid4()),
            }
        )


def test_repository_scope_always_contains_service_tenant_and_account():
    repository = SQLAlchemySupportRepository(FakeSession())
    tenant_id, account_id, ticket_id = uuid4(), uuid4(), uuid4()

    statement = repository.scoped_statement(
        SupportTicketModel,
        tenant_id,
        customer_account_id=account_id,
        entity_id=ticket_id,
    )
    compiled = statement.compile()

    assert "support_tickets.tenant_id" in str(compiled)
    assert "support_tickets.customer_account_id" in str(compiled)
    assert set(compiled.params.values()) == {tenant_id, account_id, ticket_id}


@pytest.mark.asyncio
async def test_business_support_link_does_not_create_an_erp_membership():
    service_tenant, erp_tenant, account_id, user_id = (
        uuid4(),
        uuid4(),
        uuid4(),
        uuid4(),
    )
    account = SimpleNamespace(
        id=account_id,
        account_type="BUSINESS",
        erp_tenant_id=erp_tenant,
        is_active=True,
    )
    user = SimpleNamespace(id=user_id, email="requester@example.com", display_name="Solicitante")
    repository = FakeRepository(
        first_by_model={
            SupportCustomerAccountModel: account,
            SupportAccountMembershipModel: None,
        }
    )
    repository.first_by_model[AuthUserModel] = user
    service = SupportService(repository, service_tenant)
    actor = SupportActor(kind="erp", actor_id=uuid4(), role=SUPPORT_LEAD)

    membership = await service.link_business_member(
        actor,
        account_id,
        user_id,
        erp_tenant,
        BUSINESS_REQUESTER,
        False,
    )

    assert membership["customer_account_id"] == account_id
    assert membership["erp_user_id"] == user_id
    assert membership["erp_tenant_id"] == erp_tenant
    assert membership["email"] == user.email
    assert not any(
        isinstance(entity, CompanyMembershipModel) for entity in repository.session.added
    )


@pytest.mark.asyncio
async def test_account_member_listing_returns_linked_user_display_data():
    service_tenant, erp_tenant, account_id, user_id = (
        uuid4(),
        uuid4(),
        uuid4(),
        uuid4(),
    )
    account = SimpleNamespace(id=account_id, is_active=True)
    membership = SimpleNamespace(
        id=uuid4(),
        customer_account_id=account_id,
        erp_user_id=user_id,
        erp_tenant_id=erp_tenant,
        role=BUSINESS_REQUESTER,
        can_view_account_history=False,
        is_active=True,
        created_at=datetime.now(UTC),
    )
    user = SimpleNamespace(email="requester@example.com", display_name="Solicitante")
    repository = FakeRepository(
        first_by_model={
            SupportCustomerAccountModel: account,
            AuthUserModel: user,
        },
        lists={SupportAccountMembershipModel: [membership]},
    )
    service = SupportService(repository, service_tenant)
    actor = SupportActor(kind="erp", actor_id=uuid4(), role=SUPPORT_LEAD)

    result = await service.list_account_members(actor, account_id)

    assert result[0]["email"] == user.email
    assert result[0]["display_name"] == user.display_name
    assert result[0]["erp_tenant_id"] == erp_tenant


@pytest.mark.asyncio
async def test_company_search_requires_three_characters_and_normalizes_the_term():
    service_tenant = uuid4()
    company = SimpleNamespace(id=uuid4(), trade_name="Acme")
    repository = FakeRepository()
    repository.company_candidates = [company]
    service = SupportService(repository, service_tenant)
    actor = SupportActor(kind="erp", actor_id=uuid4(), role=SUPPORT_LEAD)

    with pytest.raises(HTTPException) as error:
        await service.search_company_candidates(actor, "AB")

    assert error.value.status_code == 422
    assert not repository.company_search_calls

    result = await service.search_company_candidates(actor, "  AcMe ")

    assert result == [company]
    assert repository.company_search_calls == [(service_tenant, "acme")]


@pytest.mark.asyncio
async def test_customer_cannot_create_internal_message_and_agent_scope_is_assigned_only():
    tenant_id, account_id, ticket_id = uuid4(), uuid4(), uuid4()
    actor = _individual(account_id=account_id)
    ticket = SimpleNamespace(
        id=ticket_id,
        customer_account_id=account_id,
        requester_identity_id=actor.actor_id,
        requester_erp_user_id=None,
        assigned_to_user_id=uuid4(),
    )
    repository = FakeRepository(first_by_model={SupportTicketModel: ticket})
    service = SupportService(repository, tenant_id)

    with pytest.raises(HTTPException) as error:
        await service.create_message(
            actor,
            ticket_id,
            {"body": "Nota", "internal": True, "attachment_ids": []},
        )

    assert error.value.status_code == 403
    agent = SupportActor(kind="erp", actor_id=uuid4(), role=SUPPORT_AGENT)
    with pytest.raises(HTTPException) as agent_error:
        await service._ticket(agent, ticket_id)
    assert agent_error.value.status_code == 403


@pytest.mark.asyncio
async def test_customer_message_is_persisted_as_public_with_server_account_scope():
    tenant_id, account_id = uuid4(), uuid4()
    actor = _individual(account_id=account_id)
    ticket = SimpleNamespace(
        id=uuid4(),
        customer_account_id=account_id,
        requester_identity_id=actor.actor_id,
        requester_erp_user_id=None,
        assigned_to_user_id=uuid4(),
        first_response_at=None,
    )
    repository = FakeRepository(first_by_model={SupportTicketModel: ticket})
    service = SupportService(repository, tenant_id)

    message = await service.create_message(
        actor,
        ticket.id,
        {"body": "Segue mais detalhes.", "internal": False, "attachment_ids": []},
    )

    assert isinstance(message, SupportMessageModel)
    assert message.tenant_id == tenant_id
    assert message.customer_account_id == account_id
    assert message.is_internal is False
    assert message in repository.session.added


def test_estimate_approval_is_independent_from_business_requester_visibility():
    requester = SupportActor(kind="erp", actor_id=uuid4(), role=BUSINESS_REQUESTER)
    approver = SupportActor(kind="erp", actor_id=uuid4(), role=BUSINESS_APPROVER)

    assert not requester.can_approve_estimates
    assert not requester.can_view_financial_context
    assert approver.can_approve_estimates
    assert approver.can_view_financial_context
    assert not approver.can_view_account


def test_superuser_role_does_not_imply_support_permissions():
    superuser = SupportActor(kind="erp", actor_id=uuid4(), role="superuser")

    assert not superuser.is_staff
    assert not superuser.can_approve_estimates
    assert not superuser.can_view_account


@pytest.mark.asyncio
async def test_business_requester_can_list_equipment_with_account_scope():
    tenant_id, account_id = uuid4(), uuid4()
    equipment = SimpleNamespace(id=uuid4(), customer_account_id=account_id)
    actor = SupportActor(
        kind="erp",
        actor_id=uuid4(),
        role=BUSINESS_REQUESTER,
        customer_account_id=account_id,
    )
    repository = FakeRepository(lists={SupportEquipmentModel: [equipment]})
    service = SupportService(repository, tenant_id)

    result = await service.list_equipment(actor)

    assert result == [equipment]
    model, scoped_tenant, filters = repository.list_calls[0]
    assert model is SupportEquipmentModel
    assert scoped_tenant == tenant_id
    assert filters["customer_account_id"] == account_id


@pytest.mark.asyncio
async def test_estimate_approver_sees_only_pending_summary_in_linked_account():
    tenant_id, account_id, ticket_id, estimate_id = uuid4(), uuid4(), uuid4(), uuid4()
    ticket = SimpleNamespace(
        id=ticket_id,
        customer_account_id=account_id,
        title="Reparo do notebook",
        status="AWAITING_ESTIMATE_APPROVAL",
    )
    estimate = SimpleNamespace(
        id=estimate_id,
        version=2,
        description="Troca da tela",
        amount=Decimal("950.00"),
        currency="BRL",
        created_at=datetime.now(UTC),
    )
    actor = SupportActor(
        kind="erp",
        actor_id=uuid4(),
        role=BUSINESS_APPROVER,
        customer_account_id=account_id,
    )
    repository = FakeRepository(
        lists={
            SupportTicketModel: [ticket],
            SupportEstimateModel: [estimate],
        }
    )
    service = SupportService(repository, tenant_id)

    pending = await service.pending_estimate_approvals(actor)

    assert pending == [
        {
            "ticket_id": ticket_id,
            "title": "Reparo do notebook",
            "status": "AWAITING_ESTIMATE_APPROVAL",
            "estimate_id": estimate_id,
            "version": 2,
            "description": "Troca da tela",
            "amount": Decimal("950.00"),
            "currency": "BRL",
            "created_at": estimate.created_at,
        }
    ]
    assert repository.list_calls[0][1] == tenant_id
    assert repository.list_calls[0][2]["customer_account_id"] == account_id


@pytest.mark.asyncio
async def test_platform_superuser_can_only_opt_in_as_own_support_lead(monkeypatch):
    from fastapi.security import HTTPAuthorizationCredentials
    from jose import jwt

    from app.modules.support.presentation import dependencies

    user_id, service_tenant_id = uuid4(), uuid4()
    erp_tenant_id = service_tenant_id
    claims = {
        "sub": str(user_id),
        "tenant_id": str(erp_tenant_id),
        "token_type": "access",
        "iat": 1,
        "exp": 9999999999,
        "jti": str(uuid4()),
    }
    if settings.jwt_issuer:
        claims["iss"] = settings.jwt_issuer
    if settings.jwt_audience:
        claims["aud"] = settings.jwt_audience
    token = jwt.encode(claims, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    repository = FakeRepository(
        first_by_model={
            AuthUserModel: SimpleNamespace(
                id=user_id,
                email="support-lead@example.com",
                is_superuser=True,
                is_active=True,
                deleted_at=None,
            )
        }
    )
    monkeypatch.setattr(dependencies, "SQLAlchemySupportRepository", lambda session: repository)

    actor = await dependencies.get_support_actor(
        HTTPAuthorizationCredentials(scheme="Bearer", credentials=token),
        FakeSession(),
        service_tenant_id,
    )

    assert actor.role == SUPPORT_BOOTSTRAP_ROLE
    assert not actor.is_staff
    assert not actor.can_approve_estimates
    service = SupportService(
        FakeRepository(first_by_model={AuthUserModel: SimpleNamespace(id=user_id)}),
        service_tenant_id,
    )
    role = await service.assign_staff_role(
        actor,
        user_id,
        service_tenant_id,
        SUPPORT_LEAD,
    )
    assert role.role == SUPPORT_LEAD
    with pytest.raises(HTTPException) as error:
        await service.assign_staff_role(
            actor,
            uuid4(),
            service_tenant_id,
            SUPPORT_AGENT,
        )
    assert error.value.status_code == 403
    with pytest.raises(HTTPException) as error:
        await service.create_category(actor, "access", "Access")
    assert error.value.status_code == 403


def test_first_response_target_uses_business_calendar_and_fails_closed_without_hours():
    friday = datetime(2026, 11, 27, 16, 30, tzinfo=UTC)
    windows = [(day, time(9), time(17)) for day in range(5)]

    due = add_business_minutes(friday, 60, windows, "UTC")

    assert due == datetime(2026, 11, 30, 9, 30, tzinfo=UTC)
    assert add_business_minutes(friday, 60, [], "UTC") is None


def test_business_metrics_pause_waiting_and_resolved_time_until_reopen():
    start = datetime(2026, 11, 30, 9, tzinfo=UTC)
    events = [
        (datetime(2026, 11, 30, 10, tzinfo=UTC), "IN_PROGRESS", "WAITING_FOR_CUSTOMER"),
        (datetime(2026, 11, 30, 12, tzinfo=UTC), "WAITING_FOR_CUSTOMER", "IN_PROGRESS"),
        (datetime(2026, 11, 30, 13, tzinfo=UTC), "IN_PROGRESS", "RESOLVED"),
        (datetime(2026, 11, 30, 15, tzinfo=UTC), "RESOLVED", "IN_PROGRESS"),
        (datetime(2026, 11, 30, 16, tzinfo=UTC), "IN_PROGRESS", "RESOLVED"),
    ]

    elapsed = active_business_minutes(
        start,
        datetime(2026, 11, 30, 17, tzinfo=UTC),
        events,
        [(0, time(9), time(17))],
        "UTC",
    )

    assert elapsed == 180


@pytest.mark.asyncio
async def test_missing_service_tenant_fails_closed(monkeypatch):
    monkeypatch.setattr(settings, "support_service_tenant_id", None)

    with pytest.raises(HTTPException) as error:
        await require_support_service_tenant(FakeSession())

    assert error.value.status_code == 503


@pytest.mark.asyncio
async def test_attachment_content_type_cannot_be_spoofed():
    service = SupportService(FakeRepository(), uuid4())

    with pytest.raises(HTTPException) as error:
        await service.create_attachment(
            _individual(),
            file_name="image.png",
            content_type="image/png",
            content=b"%PDF-1.7 fake image",
            ticket_id=None,
        )

    assert error.value.status_code == 415
