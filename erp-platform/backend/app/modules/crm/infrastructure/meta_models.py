from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.database.mixins import TenantMixin, TimestampMixin
from app.database.types import UUIDType


class CRMMetaChannelCredentialModel(TenantMixin, TimestampMixin, Base):
    __tablename__ = "crm_meta_channel_credentials"
    __table_args__ = (
        UniqueConstraint("channel_account_id", name="uq_crm_meta_channel_credential"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    channel_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("crm_channel_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    encrypted_access_token: Mapped[str] = mapped_column(Text, nullable=False)
    encrypted_app_secret: Mapped[str] = mapped_column(Text, nullable=False)
    verify_token_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    graph_api_version: Mapped[str] = mapped_column(String(16), nullable=False, default="v27.0")
    token_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_webhook_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error: Mapped[str | None] = mapped_column(String(500), nullable=True)


class CRMMetaWebhookEventModel(TenantMixin, TimestampMixin, Base):
    __tablename__ = "crm_meta_webhook_events"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "provider", "external_event_id", name="uq_crm_meta_webhook_event"
        ),
        Index("ix_crm_meta_webhook_events_status", "tenant_id", "status"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    channel_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("crm_channel_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    provider: Mapped[str] = mapped_column(String(24), nullable=False)
    external_event_id: Mapped[str] = mapped_column(String(255), nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="RECEIVED", nullable=False)
    attempts: Mapped[int] = mapped_column(default=0, nullable=False)
    last_error: Mapped[str | None] = mapped_column(String(500), nullable=True)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
