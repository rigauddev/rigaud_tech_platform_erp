"""Create the technical-support pilot data model.

Revision ID: 0028_support_technical_support
Revises: 0027_transfer_audit_fix
"""

import sqlalchemy as sa
from alembic import op

revision = "0028_support_technical_support"
down_revision = "0027_transfer_audit_fix"
branch_labels = None
depends_on = None

TENANT_INDEX_TABLES = (
    "support_customer_accounts",
    "support_individual_identities",
    "support_account_memberships",
    "support_staff_roles",
    "support_categories",
    "support_agent_skills",
    "support_equipment",
    "support_tickets",
    "support_ticket_assignments",
    "support_messages",
    "support_attachments",
    "support_repair_updates",
    "support_estimates",
    "support_estimate_decisions",
    "support_response_targets",
    "support_business_hours",
    "support_audit_events",
)


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    ]


def _audit_columns() -> list[sa.Column]:
    return [
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.Column("deleted_by", sa.UUID(), nullable=True),
    ]


def upgrade() -> None:
    op.create_table(
        "support_customer_accounts",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("account_type", sa.String(length=16), nullable=False),
        sa.Column("display_name", sa.String(length=180), nullable=False),
        sa.Column("erp_tenant_id", sa.UUID(), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.CheckConstraint(
            "account_type IN ('INDIVIDUAL', 'BUSINESS')",
            name="ck_support_customer_accounts_account_type",
        ),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["erp_tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_support_customer_accounts"),
    )
    op.create_index(
        "ix_support_accounts_tenant_type",
        "support_customer_accounts",
        ["tenant_id", "account_type"],
    )

    op.create_table(
        "support_individual_identities",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=160), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        *_audit_columns(),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_support_individual_identities"),
        sa.UniqueConstraint("tenant_id", "email", name="uq_support_identity_tenant_email"),
    )
    op.create_index(
        "ix_support_identity_account",
        "support_individual_identities",
        ["tenant_id", "customer_account_id"],
    )

    op.create_table(
        "support_account_memberships",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=False),
        sa.Column("erp_user_id", sa.UUID(), nullable=False),
        sa.Column("erp_tenant_id", sa.UUID(), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column(
            "can_view_account_history", sa.Boolean(), server_default=sa.false(), nullable=False
        ),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.CheckConstraint(
            "role IN ('business_requester', 'business_admin', 'business_approver', 'business_manager')",
            name="ck_support_account_memberships_business_role",
        ),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["erp_user_id"], ["auth_users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["erp_tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_support_account_memberships"),
        sa.UniqueConstraint("tenant_id", "erp_user_id", name="uq_support_account_erp_user"),
    )

    op.create_table(
        "support_staff_roles",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("erp_user_id", sa.UUID(), nullable=False),
        sa.Column("erp_tenant_id", sa.UUID(), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.CheckConstraint(
            "role IN ('support_agent', 'support_lead')", name="ck_support_staff_roles_staff_role"
        ),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["erp_user_id"], ["auth_users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["erp_tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_support_staff_roles"),
        sa.UniqueConstraint("tenant_id", "erp_user_id", name="uq_support_staff_user"),
    )

    op.create_table(
        "support_categories",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("code", sa.String(length=40), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_support_categories"),
        sa.UniqueConstraint("tenant_id", "code", name="uq_support_category_code"),
    )

    op.create_table(
        "support_agent_skills",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("erp_user_id", sa.UUID(), nullable=False),
        sa.Column("category_id", sa.UUID(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["erp_user_id"], ["auth_users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["category_id"], ["support_categories.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_support_agent_skills"),
        sa.UniqueConstraint(
            "tenant_id", "erp_user_id", "category_id", name="uq_support_agent_skill"
        ),
    )

    op.create_table(
        "support_equipment",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=False),
        sa.Column("description", sa.String(length=240), nullable=False),
        sa.Column("serial_number", sa.String(length=120), nullable=True),
        sa.Column("status", sa.String(length=32), server_default="RECEIVED", nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_support_equipment"),
    )
    op.create_index(
        "ix_support_equipment_account",
        "support_equipment",
        ["tenant_id", "customer_account_id"],
    )

    op.create_table(
        "support_tickets",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=False),
        sa.Column("category_id", sa.UUID(), nullable=False),
        sa.Column("requester_identity_id", sa.UUID(), nullable=True),
        sa.Column("requester_erp_user_id", sa.UUID(), nullable=True),
        sa.Column("assigned_to_user_id", sa.UUID(), nullable=True),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=40), server_default="NEW", nullable=False),
        sa.Column("priority", sa.String(length=16), nullable=False),
        sa.Column("impact", sa.String(length=500), nullable=True),
        sa.Column("system_area", sa.String(length=120), nullable=True),
        sa.Column("equipment_id", sa.UUID(), nullable=True),
        sa.Column("first_response_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("first_response_due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        *_audit_columns(),
        sa.CheckConstraint(
            "status IN ('NEW', 'IN_PROGRESS', 'WAITING_FOR_CUSTOMER', "
            "'WAITING_FOR_PARTS', 'AWAITING_ESTIMATE_APPROVAL', 'RESOLVED', 'CLOSED')",
            name="ck_support_tickets_ticket_status",
        ),
        sa.CheckConstraint(
            "priority IN ('LOW', 'NORMAL', 'HIGH', 'URGENT')",
            name="ck_support_tickets_ticket_priority",
        ),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["category_id"], ["support_categories.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["requester_identity_id"], ["support_individual_identities.id"], ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(["requester_erp_user_id"], ["auth_users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["assigned_to_user_id"], ["auth_users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["equipment_id"], ["support_equipment.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_support_tickets"),
    )
    op.create_index(
        "ix_support_tickets_queue",
        "support_tickets",
        ["tenant_id", "status", "priority", "created_at"],
    )
    op.create_index(
        "ix_support_tickets_account",
        "support_tickets",
        ["tenant_id", "customer_account_id", "created_at"],
    )
    op.create_index(
        "ix_support_tickets_assignee",
        "support_tickets",
        ["tenant_id", "assigned_to_user_id", "status"],
    )

    op.create_table(
        "support_ticket_assignments",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=False),
        sa.Column("ticket_id", sa.UUID(), nullable=False),
        sa.Column("assigned_from_user_id", sa.UUID(), nullable=True),
        sa.Column("assigned_to_user_id", sa.UUID(), nullable=True),
        sa.Column("changed_by_user_id", sa.UUID(), nullable=True),
        sa.Column("reason", sa.String(length=120), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["ticket_id"], ["support_tickets.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["assigned_from_user_id"], ["auth_users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["assigned_to_user_id"], ["auth_users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["changed_by_user_id"], ["auth_users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_support_ticket_assignments"),
    )
    op.create_index(
        "ix_support_assignment_ticket",
        "support_ticket_assignments",
        ["tenant_id", "ticket_id", "created_at"],
    )

    op.create_table(
        "support_messages",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=False),
        sa.Column("ticket_id", sa.UUID(), nullable=False),
        sa.Column("actor_id", sa.UUID(), nullable=False),
        sa.Column("actor_kind", sa.String(length=20), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("is_internal", sa.Boolean(), server_default=sa.false(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["ticket_id"], ["support_tickets.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_support_messages"),
    )
    op.create_index(
        "ix_support_messages_ticket",
        "support_messages",
        ["tenant_id", "ticket_id", "created_at"],
    )

    op.create_table(
        "support_attachments",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=False),
        sa.Column("ticket_id", sa.UUID(), nullable=True),
        sa.Column("uploaded_by_id", sa.UUID(), nullable=False),
        sa.Column("file_name", sa.String(length=180), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("content", sa.LargeBinary(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["ticket_id"], ["support_tickets.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_support_attachments"),
    )
    op.create_index(
        "ix_support_attachments_account",
        "support_attachments",
        ["tenant_id", "customer_account_id", "ticket_id"],
    )

    op.create_table(
        "support_repair_updates",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=False),
        sa.Column("ticket_id", sa.UUID(), nullable=False),
        sa.Column("equipment_id", sa.UUID(), nullable=False),
        sa.Column("stage", sa.String(length=40), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("parts_note", sa.String(length=500), nullable=True),
        sa.Column("created_by_id", sa.UUID(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["ticket_id"], ["support_tickets.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["equipment_id"], ["support_equipment.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_support_repair_updates"),
    )
    op.create_index(
        "ix_support_repairs_ticket",
        "support_repair_updates",
        ["tenant_id", "ticket_id", "created_at"],
    )

    op.create_table(
        "support_estimates",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=False),
        sa.Column("ticket_id", sa.UUID(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), server_default="BRL", nullable=False),
        sa.Column("created_by_id", sa.UUID(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.CheckConstraint("amount >= 0", name="ck_support_estimates_estimate_non_negative"),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["ticket_id"], ["support_tickets.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_support_estimates"),
        sa.UniqueConstraint(
            "tenant_id", "ticket_id", "version", name="uq_support_estimate_version"
        ),
    )

    op.create_table(
        "support_estimate_decisions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=False),
        sa.Column("estimate_id", sa.UUID(), nullable=False),
        sa.Column("decision", sa.String(length=16), nullable=False),
        sa.Column("decided_by_id", sa.UUID(), nullable=False),
        sa.Column("note", sa.String(length=500), nullable=True),
        *_timestamps(),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["estimate_id"], ["support_estimates.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_support_estimate_decisions"),
        sa.UniqueConstraint("tenant_id", "estimate_id", name="uq_support_estimate_decision"),
    )

    op.create_table(
        "support_response_targets",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("category_id", sa.UUID(), nullable=True),
        sa.Column("priority", sa.String(length=16), nullable=False),
        sa.Column("target_minutes", sa.Integer(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.CheckConstraint(
            "target_minutes > 0", name="ck_support_response_targets_positive_response_target"
        ),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["category_id"], ["support_categories.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_support_response_targets"),
    )
    op.create_index(
        "uq_support_response_target_category",
        "support_response_targets",
        ["tenant_id", "category_id", "priority"],
        unique=True,
        postgresql_where=sa.text("category_id IS NOT NULL"),
    )
    op.create_index(
        "uq_support_response_target_default",
        "support_response_targets",
        ["tenant_id", "priority"],
        unique=True,
        postgresql_where=sa.text("category_id IS NULL"),
    )

    op.create_table(
        "support_business_hours",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("weekday", sa.Integer(), nullable=False),
        sa.Column("window_index", sa.Integer(), server_default="0", nullable=False),
        sa.Column("opens_at", sa.Time(), nullable=False),
        sa.Column("closes_at", sa.Time(), nullable=False),
        *_timestamps(),
        *_audit_columns(),
        sa.CheckConstraint(
            "weekday BETWEEN 0 AND 6", name="ck_support_business_hours_business_hours_weekday"
        ),
        sa.CheckConstraint(
            "window_index >= 0",
            name="ck_support_business_hours_business_hours_window_index",
        ),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_support_business_hours"),
        sa.UniqueConstraint(
            "tenant_id", "weekday", "window_index", name="uq_support_business_hours_window"
        ),
    )

    op.create_table(
        "support_audit_events",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_account_id", sa.UUID(), nullable=True),
        sa.Column("actor_id", sa.UUID(), nullable=True),
        sa.Column("actor_kind", sa.String(length=20), nullable=False),
        sa.Column("event_name", sa.String(length=100), nullable=False),
        sa.Column("entity_type", sa.String(length=64), nullable=False),
        sa.Column("entity_id", sa.UUID(), nullable=True),
        sa.Column("event_data", sa.JSON(), server_default=sa.text("'{}'"), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["customer_account_id"], ["support_customer_accounts.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_support_audit_events"),
    )
    op.create_index(
        "ix_support_audit_account",
        "support_audit_events",
        ["tenant_id", "customer_account_id", "created_at"],
    )
    for table_name in TENANT_INDEX_TABLES:
        op.create_index(f"ix_{table_name}_tenant_id", table_name, ["tenant_id"])


def downgrade() -> None:
    for table_name in reversed(TENANT_INDEX_TABLES):
        op.drop_index(f"ix_{table_name}_tenant_id", table_name=table_name)
    op.drop_index("ix_support_audit_account", table_name="support_audit_events")
    op.drop_table("support_audit_events")
    op.drop_table("support_business_hours")
    op.drop_index("uq_support_response_target_default", table_name="support_response_targets")
    op.drop_index("uq_support_response_target_category", table_name="support_response_targets")
    op.drop_table("support_response_targets")
    op.drop_table("support_estimate_decisions")
    op.drop_table("support_estimates")
    op.drop_table("support_repair_updates")
    op.drop_table("support_attachments")
    op.drop_table("support_messages")
    op.drop_table("support_ticket_assignments")
    op.drop_index("ix_support_tickets_assignee", table_name="support_tickets")
    op.drop_index("ix_support_tickets_account", table_name="support_tickets")
    op.drop_index("ix_support_tickets_queue", table_name="support_tickets")
    op.drop_table("support_tickets")
    op.drop_index("ix_support_equipment_account", table_name="support_equipment")
    op.drop_table("support_equipment")
    op.drop_table("support_agent_skills")
    op.drop_table("support_categories")
    op.drop_table("support_staff_roles")
    op.drop_table("support_account_memberships")
    op.drop_index("ix_support_identity_account", table_name="support_individual_identities")
    op.drop_table("support_individual_identities")
    op.drop_index("ix_support_accounts_tenant_type", table_name="support_customer_accounts")
    op.drop_table("support_customer_accounts")
