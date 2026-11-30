"""create devices and alarms

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "devices",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(64), nullable=False),
        sa.Column("line", sa.String(32), nullable=False),
        sa.Column("type", sa.String(32), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("status IN ('running', 'idle', 'down')", name="ck_devices_status"),
    )
    op.create_table(
        "alarms",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "device_id",
            sa.Integer(),
            sa.ForeignKey("devices.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("severity", sa.String(16), nullable=False),
        sa.Column("code", sa.String(32), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "severity IN ('critical', 'major', 'minor', 'info')", name="ck_alarms_severity"
        ),
    )
    op.create_index("ix_alarms_device_created", "alarms", ["device_id", "created_at"])
    op.create_index("ix_alarms_created", "alarms", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_alarms_created", table_name="alarms")
    op.drop_index("ix_alarms_device_created", table_name="alarms")
    op.drop_table("alarms")
    op.drop_table("devices")
