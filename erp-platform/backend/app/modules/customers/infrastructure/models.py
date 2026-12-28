from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.database.mixins import AuditMixin, SoftDeleteMixin, TenantMixin, TimestampMixin
from app.database.types import UUIDType
from app.modules.customers.domain.entities import CustomerStatus, CustomerType


class CustomerModel(TenantMixin, TimestampMixin, SoftDeleteMixin, AuditMixin, Base):
    __tablename__ = "customers"
    __table_args__ = (
        UniqueConstraint("tenant_id", "document", name="uq_customers_tenant_document"),
        Index("ix_customers_tenant_name", "tenant_id", "display_name"),
        Index("ix_customers_tenant_status", "tenant_id", "status"),
        CheckConstraint("customer_type IN ('INDIVIDUAL', 'BUSINESS')", name="customer_type"),
        CheckConstraint("status IN ('ACTIVE', 'INACTIVE')", name="customer_status"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_type: Mapped[CustomerType] = mapped_column(String(16), nullable=False)
    display_name: Mapped[str] = mapped_column(String(180), nullable=False)
    legal_name: Mapped[str | None] = mapped_column(String(180), nullable=True)
    document: Mapped[str | None] = mapped_column(String(14), nullable=True)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(15), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[CustomerStatus] = mapped_column(
        String(16), default=CustomerStatus.ACTIVE, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
