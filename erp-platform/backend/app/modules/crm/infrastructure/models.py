from uuid import UUID, uuid4

from sqlalchemy import Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.database.mixins import AuditMixin, TenantMixin, TimestampMixin
from app.database.types import UUIDType


class CRMSettingsModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    """Company-scoped CRM foundation settings."""

    __tablename__ = "crm_settings"
    __table_args__ = (UniqueConstraint("tenant_id", name="uq_crm_settings_tenant"),)

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
