"""Add verified individual onboarding and public support service descriptions.

Revision ID: 0029_support_onboarding_catalog
Revises: 0028_support_technical_support
"""

import sqlalchemy as sa
from alembic import op

revision = "0029_support_onboarding_catalog"
down_revision = "0028_support_technical_support"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "support_individual_identities",
        sa.Column("email_verified_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "support_individual_identities",
        sa.Column("email_verification_code_hash", sa.String(length=64), nullable=True),
    )
    op.add_column(
        "support_individual_identities",
        sa.Column("email_verification_expires_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "support_individual_identities",
        sa.Column("email_verification_last_sent_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "support_individual_identities",
        sa.Column(
            "email_verification_attempts",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )
    op.execute(
        "UPDATE support_individual_identities "
        "SET email_verified_at = created_at "
        "WHERE email_verified_at IS NULL"
    )
    op.add_column(
        "support_categories",
        sa.Column("description", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("support_categories", "description")
    op.drop_column("support_individual_identities", "email_verification_attempts")
    op.drop_column("support_individual_identities", "email_verification_last_sent_at")
    op.drop_column("support_individual_identities", "email_verification_expires_at")
    op.drop_column("support_individual_identities", "email_verification_code_hash")
    op.drop_column("support_individual_identities", "email_verified_at")
