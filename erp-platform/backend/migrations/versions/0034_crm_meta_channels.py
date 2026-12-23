"""Add secure Meta channel credentials and webhook inbox.

Revision ID: 0034_crm_meta_channels
Revises: 0033_crm_inbox
"""

import sqlalchemy as sa
from alembic import op

revision = "0034_crm_meta_channels"
down_revision = "0033_crm_inbox"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "crm_meta_channel_credentials",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("channel_account_id", sa.UUID(), nullable=False),
        sa.Column("encrypted_access_token", sa.Text(), nullable=False),
        sa.Column("encrypted_app_secret", sa.Text(), nullable=False),
        sa.Column("verify_token_hash", sa.String(64), nullable=False),
        sa.Column("graph_api_version", sa.String(16), server_default="v27.0", nullable=False),
        sa.Column("token_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_webhook_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.String(500), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["channel_account_id"], ["crm_channel_accounts.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("channel_account_id", name="uq_crm_meta_channel_credential"),
    )
    op.create_index(
        "ix_crm_meta_channel_credentials_tenant_id", "crm_meta_channel_credentials", ["tenant_id"]
    )
    op.create_table(
        "crm_meta_webhook_events",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("channel_account_id", sa.UUID(), nullable=False),
        sa.Column("provider", sa.String(24), nullable=False),
        sa.Column("external_event_id", sa.String(255), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(16), server_default="RECEIVED", nullable=False),
        sa.Column("attempts", sa.Integer(), server_default="0", nullable=False),
        sa.Column("last_error", sa.String(500), nullable=True),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["channel_account_id"], ["crm_channel_accounts.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "tenant_id", "provider", "external_event_id", name="uq_crm_meta_webhook_event"
        ),
    )
    op.create_index(
        "ix_crm_meta_webhook_events_tenant_id", "crm_meta_webhook_events", ["tenant_id"]
    )
    op.create_index(
        "ix_crm_meta_webhook_events_status", "crm_meta_webhook_events", ["tenant_id", "status"]
    )


def downgrade() -> None:
    op.drop_index("ix_crm_meta_webhook_events_status", table_name="crm_meta_webhook_events")
    op.drop_index("ix_crm_meta_webhook_events_tenant_id", table_name="crm_meta_webhook_events")
    op.drop_table("crm_meta_webhook_events")
    op.drop_index(
        "ix_crm_meta_channel_credentials_tenant_id", table_name="crm_meta_channel_credentials"
    )
    op.drop_table("crm_meta_channel_credentials")
