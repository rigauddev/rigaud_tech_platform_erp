from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SalesBase(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LeadCreateRequest(SalesBase):
    name: str = Field(min_length=1, max_length=180)
    email: str | None = Field(default=None, max_length=320)
    phone: str | None = Field(default=None, max_length=32)
    company_name: str | None = Field(default=None, max_length=180)
    source_id: UUID | None = None
    customer_id: UUID | None = None
    owner_user_id: UUID | None = None
    notes: str | None = Field(default=None, max_length=5000)


class LeadUpdateRequest(SalesBase):
    name: str | None = Field(default=None, min_length=1, max_length=180)
    email: str | None = Field(default=None, max_length=320)
    phone: str | None = Field(default=None, max_length=32)
    company_name: str | None = Field(default=None, max_length=180)
    source_id: UUID | None = None
    customer_id: UUID | None = None
    owner_user_id: UUID | None = None
    status: str | None = Field(default=None, max_length=24)
    notes: str | None = Field(default=None, max_length=5000)


class LeadResponse(SalesBase):
    id: UUID
    tenant_id: UUID
    name: str
    email: str | None
    phone: str | None
    company_name: str | None
    source_id: UUID | None
    customer_id: UUID | None
    owner_user_id: UUID | None
    status: str
    notes: str | None
    created_at: datetime
    updated_at: datetime


class SourceCreateRequest(SalesBase):
    code: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=120)


class SourceResponse(SalesBase):
    id: UUID
    tenant_id: UUID
    code: str
    name: str
    is_active: bool


class PipelineCreateRequest(SalesBase):
    name: str = Field(min_length=1, max_length=120)
    stages: list[str] = Field(min_length=1, max_length=30)


class PipelineResponse(SalesBase):
    id: UUID
    tenant_id: UUID
    name: str
    is_active: bool
    stages: list[dict]


class OpportunityCreateRequest(SalesBase):
    name: str = Field(min_length=1, max_length=180)
    pipeline_id: UUID
    stage_id: UUID
    lead_id: UUID | None = None
    customer_id: UUID | None = None
    owner_user_id: UUID | None = None
    amount: Decimal | None = None


class OpportunityResponse(SalesBase):
    id: UUID
    tenant_id: UUID
    name: str
    pipeline_id: UUID
    stage_id: UUID
    lead_id: UUID | None
    customer_id: UUID | None
    owner_user_id: UUID | None
    amount: Decimal | None
    status: str
    lost_reason: str | None
    created_at: datetime
    updated_at: datetime


class OpportunityStageRequest(SalesBase):
    stage_id: UUID
    status: str | None = Field(default=None, max_length=16)
    lost_reason: str | None = Field(default=None, max_length=180)


class ActivityCreateRequest(SalesBase):
    activity_type: str = Field(min_length=1, max_length=24)
    title: str = Field(min_length=1, max_length=180)
    lead_id: UUID | None = None
    opportunity_id: UUID | None = None
    assigned_to_user_id: UUID | None = None
    notes: str | None = Field(default=None, max_length=5000)
    due_at: datetime | None = None
