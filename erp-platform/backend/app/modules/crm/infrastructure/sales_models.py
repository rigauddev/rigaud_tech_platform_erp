from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.database.mixins import AuditMixin, SoftDeleteMixin, TenantMixin, TimestampMixin
from app.database.types import UUIDType


class CRMLeadSourceModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "crm_lead_sources"
    __table_args__ = (UniqueConstraint("tenant_id", "code", name="uq_crm_lead_source_code"),)
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CRMPipelineModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "crm_pipelines"
    __table_args__ = (UniqueConstraint("tenant_id", "name", name="uq_crm_pipeline_name"),)
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CRMPipelineStageModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "crm_pipeline_stages"
    __table_args__ = (UniqueConstraint("pipeline_id", "position", name="uq_crm_stage_position"),)
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    pipeline_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("crm_pipelines.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    probability: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_closed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class CRMLeadModel(TenantMixin, TimestampMixin, SoftDeleteMixin, AuditMixin, Base):
    __tablename__ = "crm_leads"
    __table_args__ = (
        Index("ix_crm_leads_tenant_status", "tenant_id", "status"),
        Index("ix_crm_leads_tenant_owner", "tenant_id", "owner_user_id"),
    )
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    source_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("crm_lead_sources.id", ondelete="SET NULL")
    )
    customer_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("customers.id", ondelete="SET NULL")
    )
    owner_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL")
    )
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(15), nullable=True)
    company_name: Mapped[str | None] = mapped_column(String(180), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="NEW", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class CRMOpportunityModel(TenantMixin, TimestampMixin, SoftDeleteMixin, AuditMixin, Base):
    __tablename__ = "crm_opportunities"
    __table_args__ = (Index("ix_crm_opportunities_tenant_status", "tenant_id", "status"),)
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    lead_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("crm_leads.id", ondelete="SET NULL")
    )
    customer_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("customers.id", ondelete="SET NULL")
    )
    pipeline_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("crm_pipelines.id", ondelete="RESTRICT"), nullable=False
    )
    stage_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("crm_pipeline_stages.id", ondelete="RESTRICT"),
        nullable=False,
    )
    owner_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL")
    )
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    status: Mapped[str] = mapped_column(String(16), default="OPEN", nullable=False)
    lost_reason: Mapped[str | None] = mapped_column(String(180), nullable=True)


class CRMOpportunityStageHistoryModel(TenantMixin, TimestampMixin, Base):
    __tablename__ = "crm_opportunity_stage_history"
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    opportunity_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("crm_opportunities.id", ondelete="CASCADE"),
        nullable=False,
    )
    from_stage_id: Mapped[UUID | None] = mapped_column(UUIDType(as_uuid=True), nullable=True)
    to_stage_id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), nullable=False)
    actor_user_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="RESTRICT"), nullable=False
    )


class CRMActivityModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "crm_activities"
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    lead_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("crm_leads.id", ondelete="CASCADE")
    )
    opportunity_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("crm_opportunities.id", ondelete="CASCADE")
    )
    assigned_to_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL")
    )
    activity_type: Mapped[str] = mapped_column(String(24), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
