"""0002_users_auth_fields

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-14

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '0002'
down_revision: Union[str, None] = '0001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('users') as batch_op:
        batch_op.add_column(sa.Column('password_hash', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('display_name', sa.String(length=100), nullable=True))
        batch_op.add_column(sa.Column('base_currency', sa.String(length=3), nullable=False, server_default='INR'))
        batch_op.add_column(sa.Column('timezone', sa.String(length=50), nullable=False, server_default='Asia/Kolkata'))
        batch_op.add_column(sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))

    with op.batch_alter_table('categories') as batch_op:
        batch_op.add_column(sa.Column('user_id', sa.String(length=64), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=True))
        batch_op.add_column(sa.Column('icon', sa.String(length=50), nullable=True))
        batch_op.add_column(sa.Column('color', sa.String(length=20), nullable=True))
        batch_op.add_column(sa.Column('is_archived', sa.Boolean(), nullable=False, server_default='0'))
        batch_op.add_column(sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
        batch_op.add_column(sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
        batch_op.create_index('ix_categories_user_id', ['user_id'])
        batch_op.create_unique_constraint('uq_categories_user_name_type', ['user_id', 'name', 'transaction_type'])


def downgrade() -> None:
    with op.batch_alter_table('categories') as batch_op:
        batch_op.drop_constraint('uq_categories_user_name_type', type_='unique')
        batch_op.drop_index('ix_categories_user_id')
        batch_op.drop_column('updated_at')
        batch_op.drop_column('created_at')
        batch_op.drop_column('is_archived')
        batch_op.drop_column('color')
        batch_op.drop_column('icon')
        batch_op.drop_column('user_id')

    with op.batch_alter_table('users') as batch_op:
        batch_op.drop_column('updated_at')
        batch_op.drop_column('timezone')
        batch_op.drop_column('base_currency')
        batch_op.drop_column('display_name')
        batch_op.drop_column('password_hash')
