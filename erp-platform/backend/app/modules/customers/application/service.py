from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.exc import IntegrityError

from app.modules.customers.application.validators import (
    normalize_document,
    normalize_email,
    normalize_optional_text,
    normalize_phone,
    normalize_text,
)
from app.modules.customers.domain.entities import CustomerStatus, CustomerType
from app.modules.customers.domain.exceptions import (
    CustomerDocumentAlreadyExistsError,
    CustomerNotFoundError,
)
from app.modules.customers.infrastructure.models import CustomerModel
from app.modules.customers.infrastructure.repository import SQLAlchemyCustomerRepository


@dataclass(frozen=True)
class CustomerCreateInput:
    tenant_id: UUID
    customer_type: CustomerType
    display_name: str
    legal_name: str | None = None
    document: str | None = None
    email: str | None = None
    phone: str | None = None
    notes: str | None = None
    actor_id: UUID | None = None


@dataclass(frozen=True)
class CustomerUpdateInput:
    display_name: str | None = None
    legal_name: str | None = None
    document: str | None = None
    email: str | None = None
    phone: str | None = None
    notes: str | None = None
    actor_id: UUID | None = None


class CustomerService:
    def __init__(self, repository: SQLAlchemyCustomerRepository) -> None:
        self.repository = repository

    async def create(self, input_data: CustomerCreateInput) -> CustomerModel:
        document = normalize_document(input_data.document)
        if document and await self.repository.exists_by_document(
            document, tenant_id=input_data.tenant_id
        ):
            raise CustomerDocumentAlreadyExistsError("Customer document already exists.")
        customer = CustomerModel(
            tenant_id=input_data.tenant_id,
            customer_type=input_data.customer_type,
            display_name=normalize_text(input_data.display_name, "display_name", max_length=180),
            legal_name=normalize_optional_text(input_data.legal_name, "legal_name", max_length=180),
            document=document,
            email=normalize_email(input_data.email),
            phone=normalize_phone(input_data.phone),
            notes=normalize_optional_text(input_data.notes, "notes", max_length=5000),
            status=CustomerStatus.ACTIVE,
            is_active=True,
            created_by=input_data.actor_id,
            updated_by=input_data.actor_id,
        )
        try:
            return await self.repository.add(customer)
        except IntegrityError as exc:
            raise CustomerDocumentAlreadyExistsError("Customer document already exists.") from exc

    async def get(self, customer_id: UUID, *, tenant_id: UUID) -> CustomerModel:
        customer = await self.repository.get_by_id(customer_id, tenant_id=tenant_id)
        if customer is None:
            raise CustomerNotFoundError("Customer not found.")
        return customer

    async def list(self, **kwargs) -> tuple[list[CustomerModel], int]:
        return await self.repository.list(**kwargs)

    async def update(
        self, customer_id: UUID, *, tenant_id: UUID, input_data: CustomerUpdateInput
    ) -> CustomerModel:
        customer = await self.get(customer_id, tenant_id=tenant_id)
        document = (
            normalize_document(input_data.document)
            if input_data.document is not None
            else customer.document
        )
        if document and await self.repository.exists_by_document(
            document, tenant_id=tenant_id, exclude_id=customer.id
        ):
            raise CustomerDocumentAlreadyExistsError("Customer document already exists.")
        if input_data.display_name is not None:
            customer.display_name = normalize_text(
                input_data.display_name, "display_name", max_length=180
            )
        if input_data.legal_name is not None:
            customer.legal_name = normalize_optional_text(
                input_data.legal_name, "legal_name", max_length=180
            )
        if input_data.document is not None:
            customer.document = document
        if input_data.email is not None:
            customer.email = normalize_email(input_data.email)
        if input_data.phone is not None:
            customer.phone = normalize_phone(input_data.phone)
        if input_data.notes is not None:
            customer.notes = normalize_optional_text(input_data.notes, "notes", max_length=5000)
        customer.updated_by = input_data.actor_id
        return customer

    async def set_active(
        self, customer_id: UUID, *, tenant_id: UUID, active: bool, actor_id: UUID
    ) -> CustomerModel:
        customer = await self.get(customer_id, tenant_id=tenant_id)
        customer.is_active = active
        customer.status = CustomerStatus.ACTIVE if active else CustomerStatus.INACTIVE
        customer.updated_by = actor_id
        return customer
