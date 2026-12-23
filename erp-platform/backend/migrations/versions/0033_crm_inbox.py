"""Create CRM internal inbox and conversation records.

Revision ID: 0033_crm_inbox
Revises: 0032_crm_sales
"""

import sqlalchemy as sa
from alembic import op

revision = "0033_crm_inbox"
down_revision = "0032_crm_sales"
branch_labels = None
depends_on = None


def common():
    return [
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
    ]


def upgrade() -> None:
    op.create_table(
        "crm_channel_accounts",
        *common(),
        sa.Column("provider", sa.String(24), nullable=False),
        sa.Column("display_name", sa.String(120), nullable=False),
        sa.Column("external_account_id", sa.String(180), nullable=False),
        sa.Column("status", sa.String(16), server_default="PENDING", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "tenant_id", "provider", "external_account_id", name="uq_crm_channel_external"
        ),
    )
    op.create_table(
        "crm_external_contacts",
        *common(),
        sa.Column("channel_account_id", sa.UUID(), nullable=False),
        sa.Column("customer_id", sa.UUID(), nullable=True),
        sa.Column("external_contact_id", sa.String(180), nullable=False),
        sa.Column("display_name", sa.String(180), nullable=True),
        sa.Column("address", sa.String(320), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["channel_account_id"], ["crm_channel_accounts.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "tenant_id", "channel_account_id", "external_contact_id", name="uq_crm_external_contact"
        ),
    )
    op.create_table(
        "crm_conversations",
        *common(),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("channel_account_id", sa.UUID(), nullable=False),
        sa.Column("external_contact_id", sa.UUID(), nullable=False),
        sa.Column("customer_id", sa.UUID(), nullable=True),
        sa.Column("assigned_to_user_id", sa.UUID(), nullable=True),
        sa.Column("subject", sa.String(180), nullable=True),
        sa.Column("status", sa.String(20), server_default="OPEN", nullable=False),
        sa.Column("priority", sa.String(16), server_default="NORMAL", nullable=False),
        sa.Column("last_message_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["channel_account_id"], ["crm_channel_accounts.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["external_contact_id"], ["crm_external_contacts.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["assigned_to_user_id"], ["auth_users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "crm_conversation_messages",
        *common(),
        sa.Column("conversation_id", sa.UUID(), nullable=False),
        sa.Column("external_message_id", sa.String(180), nullable=True),
        sa.Column("direction", sa.String(12), nullable=False),
        sa.Column("message_type", sa.String(24), server_default="TEXT", nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("status", sa.String(16), server_default="RECEIVED", nullable=False),
        sa.Column("is_internal_note", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("author_user_id", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["conversation_id"], ["crm_conversations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["author_user_id"], ["auth_users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "external_message_id", name="uq_crm_external_message"),
    )
    op.create_table(
        "crm_conversation_assignment_history",
        *common(),
        sa.Column("conversation_id", sa.UUID(), nullable=False),
        sa.Column("assigned_to_user_id", sa.UUID(), nullable=True),
        sa.Column("actor_user_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["conversation_id"], ["crm_conversations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["assigned_to_user_id"], ["auth_users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["actor_user_id"], ["auth_users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "crm_conversation_attachments",
        *common(),
        sa.Column("message_id", sa.UUID(), nullable=False),
        sa.Column("filename", sa.String(255), nullable=False),
        sa.Column("content_type", sa.String(120), nullable=False),
        sa.Column("content", sa.LargeBinary(), nullable=False),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["message_id"], ["crm_conversation_messages.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    for table in (
        "crm_channel_accounts",
        "crm_external_contacts",
        "crm_conversations",
        "crm_conversation_messages",
        "crm_conversation_assignment_history",
        "crm_conversation_attachments",
    ):
        op.create_index(f"ix_{table}_tenant_id", table, ["tenant_id"])
    op.create_index(
        "ix_crm_conversations_tenant_status", "crm_conversations", ["tenant_id", "status"]
    )
    op.create_index(
        "ix_crm_messages_conversation_created",
        "crm_conversation_messages",
        ["conversation_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_crm_messages_conversation_created", table_name="crm_conversation_messages")
    op.drop_index("ix_crm_conversations_tenant_status", table_name="crm_conversations")
    for table in (
        "crm_channel_accounts",
        "crm_external_contacts",
        "crm_conversations",
        "crm_conversation_messages",
        "crm_conversation_assignment_history",
        "crm_conversation_attachments",
    ):
        op.drop_index(f"ix_{table}_tenant_id", table_name=table)
    for table in (
        "crm_conversation_attachments",
        "crm_conversation_assignment_history",
        "crm_conversation_messages",
        "crm_conversations",
        "crm_external_contacts",
        "crm_channel_accounts",
    ):
        op.drop_table(table)
