from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.modules.customers.domain.entities import CustomerStatus, CustomerType


class CustomerBaseRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    customer_type: CustomerType
    display_name: str = Field(min_length=1, max_length=180)
    legal_name: str | None = Field(default=None, max_length=180)
    document: str | None = Field(default=None, max_length=32)
    email: str | None = Field(default=None, max_length=320)
    phone: str | None = Field(default=None, max_length=32)
    notes: str | None = Field(default=None, max_length=5000)


class CustomerCreateRequest(CustomerBaseRequest):
    pass


class CustomerUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: str | None = Field(default=None, min_length=1, max_length=180)
    legal_name: str | None = Field(default=None, max_length=180)
    document: str | None = Field(default=None, max_length=32)
    email: str | None = Field(default=None, max_length=320)
    phone: str | None = Field(default=None, max_length=32)
    notes: str | None = Field(default=None, max_length=5000)


class CustomerResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    tenant_id: UUID
    customer_type: CustomerType
    display_name: str
    legal_name: str | None
    document: str | None
    email: str | None
    phone: str | None
    notes: str | None
    status: CustomerStatus
    is_active: bool
    created_at: datetime
    updated_at: datetime
