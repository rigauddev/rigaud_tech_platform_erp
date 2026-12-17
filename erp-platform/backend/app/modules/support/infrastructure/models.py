from datetime import datetime, time
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.database.mixins import AuditMixin, TenantMixin, TimestampMixin
from app.database.types import UUIDType


class SupportCustomerAccountModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_customer_accounts"
    __table_args__ = (
        Index("ix_support_accounts_tenant_type", "tenant_id", "account_type"),
        CheckConstraint("account_type IN ('INDIVIDUAL', 'BUSINESS')", name="account_type"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    account_type: Mapped[str] = mapped_column(String(16), nullable=False)
    display_name: Mapped[str] = mapped_column(String(180), nullable=False)
    erp_tenant_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class SupportIndividualIdentityModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_individual_identities"
    __table_args__ = (
        UniqueConstraint("tenant_id", "email", name="uq_support_identity_tenant_email"),
        Index("ix_support_identity_account", "tenant_id", "customer_account_id"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    email: Mapped[str] = mapped_column(String(320), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(160), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    email_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    email_verification_code_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    email_verification_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    email_verification_last_sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    email_verification_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SupportAccountMembershipModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_account_memberships"
    __table_args__ = (
        UniqueConstraint("tenant_id", "erp_user_id", name="uq_support_account_erp_user"),
        CheckConstraint(
            "role IN ('business_requester', 'business_admin', 'business_approver', 'business_manager')",
            name="business_role",
        ),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    erp_user_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="CASCADE"), nullable=False
    )
    erp_tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(32), nullable=False)
    can_view_account_history: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class SupportStaffRoleModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_staff_roles"
    __table_args__ = (
        UniqueConstraint("tenant_id", "erp_user_id", name="uq_support_staff_user"),
        CheckConstraint("role IN ('support_agent', 'support_lead')", name="staff_role"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    erp_user_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="CASCADE"), nullable=False
    )
    erp_tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(32), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class SupportCategoryModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_categories"
    __table_args__ = (UniqueConstraint("tenant_id", "code", name="uq_support_category_code"),)

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class SupportAgentSkillModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_agent_skills"
    __table_args__ = (
        UniqueConstraint("tenant_id", "erp_user_id", "category_id", name="uq_support_agent_skill"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    erp_user_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="CASCADE"), nullable=False
    )
    category_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_categories.id", ondelete="CASCADE"),
        nullable=False,
    )


class SupportTicketModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_tickets"
    __table_args__ = (
        Index("ix_support_tickets_queue", "tenant_id", "status", "priority", "created_at"),
        Index("ix_support_tickets_account", "tenant_id", "customer_account_id", "created_at"),
        Index("ix_support_tickets_assignee", "tenant_id", "assigned_to_user_id", "status"),
        CheckConstraint(
            "status IN ('NEW', 'IN_PROGRESS', 'WAITING_FOR_CUSTOMER', "
            "'WAITING_FOR_PARTS', 'AWAITING_ESTIMATE_APPROVAL', 'RESOLVED', 'CLOSED')",
            name="ticket_status",
        ),
        CheckConstraint("priority IN ('LOW', 'NORMAL', 'HIGH', 'URGENT')", name="ticket_priority"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    category_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_categories.id", ondelete="RESTRICT"),
        nullable=False,
    )
    requester_identity_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_individual_identities.id", ondelete="SET NULL"),
        nullable=True,
    )
    requester_erp_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL"), nullable=True
    )
    assigned_to_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="NEW", nullable=False)
    priority: Mapped[str] = mapped_column(String(16), nullable=False)
    impact: Mapped[str | None] = mapped_column(String(500), nullable=True)
    system_area: Mapped[str | None] = mapped_column(String(120), nullable=True)
    equipment_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_equipment.id", ondelete="SET NULL"),
        nullable=True,
    )
    first_response_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    first_response_due_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SupportTicketAssignmentModel(TenantMixin, TimestampMixin, Base):
    __tablename__ = "support_ticket_assignments"
    __table_args__ = (
        Index("ix_support_assignment_ticket", "tenant_id", "ticket_id", "created_at"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    ticket_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("support_tickets.id", ondelete="CASCADE"), nullable=False
    )
    assigned_from_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL"), nullable=True
    )
    assigned_to_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL"), nullable=True
    )
    changed_by_user_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("auth_users.id", ondelete="SET NULL"), nullable=True
    )
    reason: Mapped[str] = mapped_column(String(120), nullable=False)


class SupportMessageModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_messages"
    __table_args__ = (Index("ix_support_messages_ticket", "tenant_id", "ticket_id", "created_at"),)

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    ticket_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("support_tickets.id", ondelete="CASCADE"), nullable=False
    )
    actor_id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), nullable=False)
    actor_kind: Mapped[str] = mapped_column(String(20), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    is_internal: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class SupportAttachmentModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_attachments"
    __table_args__ = (
        Index("ix_support_attachments_account", "tenant_id", "customer_account_id", "ticket_id"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    ticket_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("support_tickets.id", ondelete="SET NULL"), nullable=True
    )
    uploaded_by_id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), nullable=False)
    file_name: Mapped[str] = mapped_column(String(180), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)


class SupportEquipmentModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_equipment"
    __table_args__ = (Index("ix_support_equipment_account", "tenant_id", "customer_account_id"),)

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    description: Mapped[str] = mapped_column(String(240), nullable=False)
    serial_number: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="RECEIVED", nullable=False)


class SupportRepairUpdateModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_repair_updates"
    __table_args__ = (Index("ix_support_repairs_ticket", "tenant_id", "ticket_id", "created_at"),)

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    ticket_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("support_tickets.id", ondelete="CASCADE"), nullable=False
    )
    equipment_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_equipment.id", ondelete="RESTRICT"),
        nullable=False,
    )
    stage: Mapped[str] = mapped_column(String(40), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    parts_note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_by_id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), nullable=False)


class SupportEstimateModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_estimates"
    __table_args__ = (
        UniqueConstraint("tenant_id", "ticket_id", "version", name="uq_support_estimate_version"),
        CheckConstraint("amount >= 0", name="estimate_non_negative"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    ticket_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("support_tickets.id", ondelete="CASCADE"), nullable=False
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="BRL", nullable=False)
    created_by_id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), nullable=False)


class SupportEstimateDecisionModel(TenantMixin, TimestampMixin, Base):
    __tablename__ = "support_estimate_decisions"
    __table_args__ = (
        UniqueConstraint("tenant_id", "estimate_id", name="uq_support_estimate_decision"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    estimate_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_estimates.id", ondelete="CASCADE"),
        nullable=False,
    )
    decision: Mapped[str] = mapped_column(String(16), nullable=False)
    decided_by_id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), nullable=False)
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)


class SupportResponseTargetModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_response_targets"
    __table_args__ = (
        Index(
            "uq_support_response_target_category",
            "tenant_id",
            "category_id",
            "priority",
            unique=True,
            postgresql_where=text("category_id IS NOT NULL"),
        ),
        Index(
            "uq_support_response_target_default",
            "tenant_id",
            "priority",
            unique=True,
            postgresql_where=text("category_id IS NULL"),
        ),
        CheckConstraint("target_minutes > 0", name="positive_response_target"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    category_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_categories.id", ondelete="CASCADE"),
        nullable=True,
    )
    priority: Mapped[str] = mapped_column(String(16), nullable=False)
    target_minutes: Mapped[int] = mapped_column(Integer, nullable=False)


class SupportBusinessHoursModel(TenantMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "support_business_hours"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "weekday", "window_index", name="uq_support_business_hours_window"
        ),
        CheckConstraint("weekday BETWEEN 0 AND 6", name="business_hours_weekday"),
        CheckConstraint("window_index >= 0", name="business_hours_window_index"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    weekday: Mapped[int] = mapped_column(Integer, nullable=False)
    window_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    opens_at: Mapped[time] = mapped_column(nullable=False)
    closes_at: Mapped[time] = mapped_column(nullable=False)


class SupportAuditEventModel(TenantMixin, TimestampMixin, Base):
    __tablename__ = "support_audit_events"
    __table_args__ = (
        Index("ix_support_audit_account", "tenant_id", "customer_account_id", "created_at"),
    )

    id: Mapped[UUID] = mapped_column(UUIDType(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(
        UUIDType(as_uuid=True), ForeignKey("companies.id", ondelete="RESTRICT"), nullable=False
    )
    customer_account_id: Mapped[UUID | None] = mapped_column(
        UUIDType(as_uuid=True),
        ForeignKey("support_customer_accounts.id", ondelete="CASCADE"),
        nullable=True,
    )
    actor_id: Mapped[UUID | None] = mapped_column(UUIDType(as_uuid=True), nullable=True)
    actor_kind: Mapped[str] = mapped_column(String(20), nullable=False)
    event_name: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[UUID | None] = mapped_column(UUIDType(as_uuid=True), nullable=True)
    event_data: Mapped[dict[str, object]] = mapped_column(JSON, default=dict, nullable=False)
