"""Create the canonical tenant-scoped customer registry.

Revision ID: 0031_customers_core
Revises: 0030_crm_settings
"""

import sqlalchemy as sa
from alembic import op

revision = "0031_customers_core"
down_revision = "0030_crm_settings"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "customers",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("customer_type", sa.String(length=16), nullable=False),
        sa.Column("display_name", sa.String(length=180), nullable=False),
        sa.Column("legal_name", sa.String(length=180), nullable=True),
        sa.Column("document", sa.String(length=14), nullable=True),
        sa.Column("email", sa.String(length=320), nullable=True),
        sa.Column("phone", sa.String(length=15), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=16), server_default="ACTIVE", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.Column("deleted_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["companies.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "document", name="uq_customers_tenant_document"),
        sa.CheckConstraint("customer_type IN ('INDIVIDUAL', 'BUSINESS')", name="customer_type"),
        sa.CheckConstraint("status IN ('ACTIVE', 'INACTIVE')", name="customer_status"),
    )
    op.create_index("ix_customers_tenant_id", "customers", ["tenant_id"])
    op.create_index("ix_customers_tenant_name", "customers", ["tenant_id", "display_name"])
    op.create_index("ix_customers_tenant_status", "customers", ["tenant_id", "status"])


def downgrade() -> None:
    op.drop_index("ix_customers_tenant_status", table_name="customers")
    op.drop_index("ix_customers_tenant_name", table_name="customers")
    op.drop_index("ix_customers_tenant_id", table_name="customers")
    op.drop_table("customers")
