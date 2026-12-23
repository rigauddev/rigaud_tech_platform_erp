import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_session
from app.modules.audit.application.service import AuditEventInput, AuditService
from app.modules.audit.infrastructure.repositories import SQLAlchemyAuditEventRepository
from app.modules.auth.domain.entities import AuthenticatedUser
from app.modules.auth.presentation.dependencies import get_current_user
from app.modules.customers.application.service import (
    CustomerCreateInput,
    CustomerService,
    CustomerUpdateInput,
)
from app.modules.customers.domain.entities import CustomerStatus, CustomerType
from app.modules.customers.domain.exceptions import (
    CustomerDocumentAlreadyExistsError,
    CustomerError,
    CustomerNotFoundError,
)
from app.modules.customers.domain.permissions import can_manage_customers, can_read_customers
from app.modules.customers.infrastructure.repository import SQLAlchemyCustomerRepository
from app.modules.customers.presentation.schemas import (
    CustomerCreateRequest,
    CustomerResponse,
    CustomerUpdateRequest,
)
from app.shared.api.responses import PaginationMeta, error_response, success_response

router = APIRouter(prefix="/customers", tags=["Customers"])
SessionDependency = Annotated[AsyncSession, Depends(get_async_session)]
CurrentUserDependency = Annotated[AuthenticatedUser, Depends(get_current_user)]
PageQuery = Annotated[int, Query(ge=1)]
PageSizeQuery = Annotated[int, Query(ge=1, le=100)]
SearchQuery = Annotated[str | None, Query(max_length=120)]
logger = logging.getLogger("application")


def _service(session: AsyncSession) -> CustomerService:
    return CustomerService(SQLAlchemyCustomerRepository(session))


def _response(customer) -> CustomerResponse:
    return CustomerResponse.model_validate(customer, from_attributes=True)


def _snapshot(customer) -> dict[str, object]:
    return {
        "id": str(customer.id),
        "tenant_id": str(customer.tenant_id),
        "customer_type": customer.customer_type,
        "display_name": customer.display_name,
        "document": customer.document,
        "email": customer.email,
        "status": customer.status,
        "is_active": customer.is_active,
    }


async def _audit(session, *, event_name: str, action: str, customer, actor_id: UUID, before=None):
    await AuditService(SQLAlchemyAuditEventRepository(session)).record_event(
        AuditEventInput(
            event_name=event_name,
            module="customers",
            action=action,
            entity_type="customer",
            entity_id=customer.id,
            tenant_id=customer.tenant_id,
            actor_user_id=actor_id,
            before_data=before,
            after_data=_snapshot(customer),
        )
    )


def _handle_error(exc: CustomerError) -> JSONResponse:
    if isinstance(exc, CustomerNotFoundError):
        return error_response("CUSTOMER_NOT_FOUND")
    if isinstance(exc, CustomerDocumentAlreadyExistsError):
        return error_response("CUSTOMER_DOCUMENT_ALREADY_EXISTS")
    return error_response("CUSTOMER_INVALID_DATA")


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
async def create_customer(
    payload: CustomerCreateRequest,
    request: Request,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_manage_customers(current_user):
        return error_response("AUTH_FORBIDDEN")
    try:
        customer = await _service(session).create(
            CustomerCreateInput(
                tenant_id=current_user.tenant_id,
                customer_type=payload.customer_type,
                display_name=payload.display_name,
                legal_name=payload.legal_name,
                document=payload.document,
                email=payload.email,
                phone=payload.phone,
                notes=payload.notes,
                actor_id=current_user.id,
            )
        )
        await _audit(
            session,
            event_name="customer.created",
            action="created",
            customer=customer,
            actor_id=current_user.id,
        )
        await session.commit()
        return success_response(
            "CUSTOMER_CREATED", data=_response(customer).model_dump(mode="json")
        )
    except CustomerError as exc:
        await session.rollback()
        logger.warning(
            "customer.creation.failed", extra={"request_id": request.headers.get("x-request-id")}
        )
        return _handle_error(exc)


@router.get("", response_model=list[CustomerResponse])
async def list_customers(
    session: SessionDependency,
    current_user: CurrentUserDependency,
    page: PageQuery = 1,
    page_size: PageSizeQuery = 20,
    search: SearchQuery = None,
    customer_type: CustomerType | None = None,
    customer_status: Annotated[CustomerStatus | None, Query(alias="status")] = None,
):
    if not can_read_customers(current_user):
        return error_response("AUTH_FORBIDDEN")
    items, total = await _service(session).list(
        tenant_id=current_user.tenant_id,
        page=page,
        page_size=page_size,
        search=search,
        customer_type=customer_type,
        status=customer_status,
    )
    return success_response(
        "CUSTOMER_LIST_RETRIEVED",
        data=[_response(item).model_dump(mode="json") for item in items],
        meta=PaginationMeta.from_total(page=page, page_size=page_size, total=total),
    )


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    customer_id: UUID, session: SessionDependency, current_user: CurrentUserDependency
):
    if not can_read_customers(current_user):
        return error_response("AUTH_FORBIDDEN")
    try:
        customer = await _service(session).get(customer_id, tenant_id=current_user.tenant_id)
        return success_response(
            "CUSTOMER_RETRIEVED", data=_response(customer).model_dump(mode="json")
        )
    except CustomerError as exc:
        return _handle_error(exc)


@router.patch("/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: UUID,
    payload: CustomerUpdateRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_manage_customers(current_user):
        return error_response("AUTH_FORBIDDEN")
    try:
        customer = await _service(session).get(customer_id, tenant_id=current_user.tenant_id)
        before = _snapshot(customer)
        customer = await _service(session).update(
            customer_id,
            tenant_id=current_user.tenant_id,
            input_data=CustomerUpdateInput(**payload.model_dump(), actor_id=current_user.id),
        )
        await _audit(
            session,
            event_name="customer.updated",
            action="updated",
            customer=customer,
            actor_id=current_user.id,
            before=before,
        )
        await session.commit()
        return success_response(
            "CUSTOMER_UPDATED", data=_response(customer).model_dump(mode="json")
        )
    except CustomerError as exc:
        await session.rollback()
        return _handle_error(exc)


@router.post("/{customer_id}/activate", response_model=CustomerResponse)
@router.post("/{customer_id}/deactivate", response_model=CustomerResponse)
async def set_customer_status(
    customer_id: UUID,
    request: Request,
    session: SessionDependency,
    current_user: CurrentUserDependency,
):
    if not can_manage_customers(current_user):
        return error_response("AUTH_FORBIDDEN")
    active = request.url.path.endswith("/activate")
    try:
        customer = await _service(session).set_active(
            customer_id,
            tenant_id=current_user.tenant_id,
            active=active,
            actor_id=current_user.id,
        )
        await _audit(
            session,
            event_name="customer.activated" if active else "customer.deactivated",
            action="activated" if active else "deactivated",
            customer=customer,
            actor_id=current_user.id,
        )
        await session.commit()
        return success_response(
            "CUSTOMER_ACTIVATED" if active else "CUSTOMER_DEACTIVATED",
            data=_response(customer).model_dump(mode="json"),
        )
    except CustomerError as exc:
        await session.rollback()
        return _handle_error(exc)
