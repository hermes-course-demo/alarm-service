"""drop redundant alarm index

ix_alarms_created already covers created_at lookups; the composite index only adds
write cost on every alarm insert.

Revision ID: 0002
Revises: 0001
"""

from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    op.drop_index("ix_alarms_device_created", table_name="alarms")


def downgrade() -> None:
    op.create_index("ix_alarms_device_created", "alarms", ["device_id", "created_at"])
