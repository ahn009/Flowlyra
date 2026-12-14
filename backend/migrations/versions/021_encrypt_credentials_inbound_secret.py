"""Encrypt channel/integration credentials at rest; inbound email secret.

Revision ID: 021_encrypt_credentials
Revises: 020_billing_subscriptions
Create Date: 2026-12-14

channel_connections.credentials and integrations.config/credentials move
from JSONB to TEXT so the application can store them Fernet-encrypted
(EncryptedJSON type). Existing JSON values are cast to their text form;
the application reads legacy plaintext JSON transparently and encrypts on
next write. Downgrade casts back to JSONB and will fail for rows already
encrypted, by design.
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "021_encrypt_credentials"
down_revision = "020_billing_subscriptions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("organizations", sa.Column("inbound_email_secret", sa.Text(), nullable=True))
    op.alter_column(
        "channel_connections", "credentials",
        existing_type=postgresql.JSONB(), type_=sa.Text(),
        postgresql_using="credentials::text",
    )
    op.alter_column(
        "integrations", "config",
        existing_type=postgresql.JSONB(), type_=sa.Text(),
        postgresql_using="config::text",
    )
    op.alter_column(
        "integrations", "credentials",
        existing_type=postgresql.JSONB(), type_=sa.Text(),
        postgresql_using="credentials::text",
    )


def downgrade() -> None:
    op.alter_column(
        "integrations", "credentials",
        existing_type=sa.Text(), type_=postgresql.JSONB(),
        postgresql_using="credentials::jsonb",
    )
    op.alter_column(
        "integrations", "config",
        existing_type=sa.Text(), type_=postgresql.JSONB(),
        postgresql_using="config::jsonb",
    )
    op.alter_column(
        "channel_connections", "credentials",
        existing_type=sa.Text(), type_=postgresql.JSONB(),
        postgresql_using="credentials::jsonb",
    )
    op.drop_column("organizations", "inbound_email_secret")
