"""Add company-scoped CRM foundation settings.

Revision ID: 0030_crm_settings
Revises: 0029_support_onboarding_catalog
"""

import sqlalchemy as sa
from alembic import op

revision = "0030_crm_settings"
down_revision = "0029_support_onboarding_catalog"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "crm_settings",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.Column("deleted_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", name="uq_crm_settings_tenant"),
    )
    op.create_index("ix_crm_settings_tenant_id", "crm_settings", ["tenant_id"])


def downgrade() -> None:
    op.drop_index("ix_crm_settings_tenant_id", table_name="crm_settings")
    op.drop_table("crm_settings")
