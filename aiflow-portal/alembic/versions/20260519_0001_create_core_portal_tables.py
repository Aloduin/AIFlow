"""create core portal tables

Revision ID: 20260519_0001
Revises:
Create Date: 2026-05-19
"""

from alembic import op

import app.models  # noqa: F401
from app.models.base import Base

revision = "20260519_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    Base.metadata.drop_all(bind=op.get_bind())
