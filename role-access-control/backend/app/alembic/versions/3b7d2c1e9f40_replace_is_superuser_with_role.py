"""Replace is_superuser with role

Revision ID: 3b7d2c1e9f40
Revises: fe56fa70289e
Create Date: 2026-12-08 17:30:00.000000

Safe on a populated table: add nullable column -> backfill -> constrain -> drop old column.
Mapping: is_superuser = true -> 'admin', everyone else -> 'member'. Nobody becomes 'manager'.
is_active and all other data are untouched.

Downgrade restores is_superuser = (role = 'admin'). This loses information:
managers become regular (non-superuser) users.
"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3b7d2c1e9f40'
down_revision = 'fe56fa70289e'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('user', sa.Column('role', sa.String(length=16), nullable=True))
    op.execute(
        """UPDATE "user" SET role = CASE WHEN is_superuser THEN 'admin' ELSE 'member' END"""
    )
    op.alter_column('user', 'role', nullable=False, server_default='member')
    op.create_check_constraint(
        'ck_user_role', 'user', "role IN ('admin', 'manager', 'member')"
    )
    op.drop_column('user', 'is_superuser')


def downgrade():
    op.add_column('user', sa.Column('is_superuser', sa.Boolean(), nullable=True))
    op.execute("""UPDATE "user" SET is_superuser = (role = 'admin')""")
    op.alter_column('user', 'is_superuser', nullable=False)
    op.drop_constraint('ck_user_role', 'user', type_='check')
    op.drop_column('user', 'role')
