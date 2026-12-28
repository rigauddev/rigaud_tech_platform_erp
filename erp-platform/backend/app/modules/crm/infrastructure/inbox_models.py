from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.database.mixins import AuditMixin, SoftDeleteMixin, TenantMixin, TimestampMixin
from app.database.types import UUIDType


class CRMChannelAccountModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "crm_channel_accounts"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "provider", "external_account_id", name="uq_crm_channel_external"
        ),
    )
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    provider: Mapped[str] = mapped_column(String(24), nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    external_account_id: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="PENDING", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class CRMExternalContactModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "crm_external_contacts"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "channel_account_id", "external_contact_id", name="uq_crm_external_contact"
        ),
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
    customer_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("customers.id", ondelete="SET NULL")
    )
    external_contact_id: Mapped[str] = mapped_column(String(180), nullable=False)
    display_name: Mapped[str | None] = mapped_column(String(180), nullable=True)
    address: Mapped[str | None] = mapped_column(String(320), nullable=True)


class CRMConversationModel(TenantMixin, TimestampMixin, SoftDeleteMixin, AuditMixin, Base):
    __tablename__ = "crm_conversations"
    __table_args__ = (Index("ix_crm_conversations_tenant_status", "tenant_id", "status"),)
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    channel_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("crm_channel_accounts.id", ondelete="RESTRICT"),
        nullable=False,
    )
    external_contact_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("crm_external_contacts.id", ondelete="RESTRICT"),
        nullable=False,
    )
    customer_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("customers.id", ondelete="SET NULL")
    )
    assigned_to_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL")
    )
    subject: Mapped[str | None] = mapped_column(String(180), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="OPEN", nullable=False)
    priority: Mapped[str] = mapped_column(String(16), default="NORMAL", nullable=False)
    last_message_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class CRMConversationMessageModel(TenantMixin, TimestampMixin, Base):
    __tablename__ = "crm_conversation_messages"
    __table_args__ = (
        UniqueConstraint("tenant_id", "external_message_id", name="uq_crm_external_message"),
        Index("ix_crm_messages_conversation_created", "conversation_id", "created_at"),
    )
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    conversation_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("crm_conversations.id", ondelete="CASCADE"),
        nullable=False,
    )
    external_message_id: Mapped[str | None] = mapped_column(String(180), nullable=True)
    direction: Mapped[str] = mapped_column(String(12), nullable=False)
    message_type: Mapped[str] = mapped_column(String(24), default="TEXT", nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="RECEIVED", nullable=False)
    is_internal_note: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    author_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL")
    )


class CRMConversationAssignmentHistoryModel(TenantMixin, TimestampMixin, Base):
    __tablename__ = "crm_conversation_assignment_history"
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    conversation_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("crm_conversations.id", ondelete="CASCADE"),
        nullable=False,
    )
    assigned_to_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL")
    )
    actor_user_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="RESTRICT"), nullable=False
    )


class CRMConversationAttachmentModel(TenantMixin, TimestampMixin, Base):
    __tablename__ = "crm_conversation_attachments"
    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    message_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("crm_conversation_messages.id", ondelete="CASCADE"),
        nullable=False,
    )
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(120), nullable=False)
    content: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
