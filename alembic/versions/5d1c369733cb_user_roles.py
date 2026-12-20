"""user roles

Revision ID: 5d1c369733cb
Revises: db3acb37e462
Create Date: 2026-12-20 22:55:10.639934

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5d1c369733cb'
down_revision: Union[str, Sequence[str], None] = 'db3acb37e462'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


user_role = sa.Enum('ADMIN', 'LIBRARIAN', 'READER', name='user_role')


def upgrade() -> None:
    """Upgrade schema."""
    user_role.create(op.get_bind(), checkfirst=True)
    op.add_column('users', sa.Column('role', user_role, server_default='READER', nullable=False))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('users', 'role')
    user_role.drop(op.get_bind(), checkfirst=True)
