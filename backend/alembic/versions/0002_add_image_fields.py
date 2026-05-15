"""add image fields

Revision ID: 0002_add_image_fields
Revises: 0001_initial
Create Date: 2026-04-16
"""

from alembic import op
import sqlalchemy as sa


revision = "0002_add_image_fields"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("profile_photo_id", sa.String(length=64), nullable=True))
    op.add_column("posts", sa.Column("image_id", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("posts", "image_id")
    op.drop_column("users", "profile_photo_id")
