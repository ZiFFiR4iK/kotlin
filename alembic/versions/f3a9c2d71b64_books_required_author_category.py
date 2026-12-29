"""books: required author and category

Revision ID: f3a9c2d71b64
Revises: 5d1c369733cb
Create Date: 2026-12-29 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f3a9c2d71b64'
down_revision: Union[str, Sequence[str], None] = '5d1c369733cb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column('books', 'author_id',
               existing_type=sa.Integer(),
               nullable=False)
    op.alter_column('books', 'category_id',
               existing_type=sa.Integer(),
               nullable=False)


def downgrade() -> None:
    op.alter_column('books', 'category_id',
               existing_type=sa.Integer(),
               nullable=True)
    op.alter_column('books', 'author_id',
               existing_type=sa.Integer(),
               nullable=True)