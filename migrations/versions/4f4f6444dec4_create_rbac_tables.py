"""create_rbac_tables

Revision ID: 4f4f6444dec4
Revises: 958b8823a46f
Create Date: 2026-03-21 16:12:01.458337

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = '4f4f6444dec4'
down_revision: Union[str, Sequence[str], None] = '958b8823a46f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('roles',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('name', sa.String(50), nullable=False, unique=True))
    op.create_table('permissions',
                    sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('action', sa.String(50), nullable=False, unique=True))
    op.create_table('role_permissions',
                    sa.Column('role_id', sa.Integer(), sa.ForeignKey('roles.id'), primary_key=True),
                    sa.Column('perm_id', sa.Integer(), sa.ForeignKey('permissions.id'), primary_key=True),
                    sa.Column('scope', sa.String(50), nullable=False))
    op.execute("INSERT INTO roles(name) VALUES ('admin'), ('user');")
    op.execute("INSERT INTO permissions(action) VALUES ('read'), ('add'), ('update'), ('delete');")
    op.execute("""
               INSERT INTO role_permissions(role_id, perm_id, scope) VALUES
               (1, 1 ,'all'), (1, 2, 'all'), (1, 3, 'all'), (1, 4, 'all'),
               (2, 1 ,'all'), (2, 2, 'all'), (2, 3, 'own'), (2, 4, 'own');
               """)

def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('role_permissions')
    op.drop_table('permissions')
    op.drop_table('roles')
