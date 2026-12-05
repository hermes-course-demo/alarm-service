"""restore device/time alarm index

Revision ID: 0003
Revises: 0002
"""

from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade() -> None:
    # Avoid blocking alarm inserts while rebuilding the index on the large table.
    with op.get_context().autocommit_block():
        # A failed concurrent build can leave an invalid index with this name.
        op.execute("DROP INDEX CONCURRENTLY IF EXISTS ix_alarms_device_created")
        op.create_index(
            "ix_alarms_device_created",
            "alarms",
            ["device_id", "created_at"],
            postgresql_concurrently=True,
        )


def downgrade() -> None:
    with op.get_context().autocommit_block():
        op.drop_index(
            "ix_alarms_device_created",
            table_name="alarms",
            postgresql_concurrently=True,
        )
