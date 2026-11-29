"""0005_recurring_rules_and_transaction_links

Revision ID: 0005
Revises: 0004
Create Date: 2026-11-14

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '0005'
down_revision: Union[str, None] = '0004'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'recurring_rules',
        sa.Column('id', sa.String(length=64), primary_key=True),
        sa.Column('user_id', sa.String(length=64), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(length=150), nullable=False),
        sa.Column('merchant_name', sa.String(length=255), nullable=True),
        sa.Column('transaction_type', sa.String(length=20), nullable=False, server_default='expense'),
        sa.Column('amount', sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column('category_id', sa.String(length=64), sa.ForeignKey('categories.id', ondelete='SET NULL'), nullable=True),
        sa.Column('frequency', sa.String(length=20), nullable=False, server_default='monthly'),
        sa.Column('day_of_period', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('last_materialized_on', sa.Date(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('user_id', 'title', 'frequency', name='uq_recurring_rules_user_title_freq'),
    )
    op.create_index('ix_recurring_rules_user_id', 'recurring_rules', ['user_id'])
    op.create_index('ix_recurring_rules_category_id', 'recurring_rules', ['category_id'])

    with op.batch_alter_table('transactions') as batch_op:
        batch_op.add_column(sa.Column('recurring_rule_id', sa.String(length=64), sa.ForeignKey('recurring_rules.id', ondelete='SET NULL'), nullable=True))
        batch_op.add_column(sa.Column('source', sa.String(length=20), nullable=False, server_default='manual'))
        batch_op.add_column(sa.Column('notes', sa.Text(), nullable=True))
        batch_op.create_index('ix_transactions_recurring_rule_id', ['recurring_rule_id'])
        batch_op.create_index('ix_transactions_user_cat_date', ['user_id', 'category_id', 'transaction_date'])
        batch_op.create_unique_constraint('uq_transactions_rule_date', ['recurring_rule_id', 'transaction_date'])


def downgrade() -> None:
    with op.batch_alter_table('transactions') as batch_op:
        batch_op.drop_constraint('uq_transactions_rule_date', type_='unique')
        batch_op.drop_index('ix_transactions_user_cat_date')
        batch_op.drop_index('ix_transactions_recurring_rule_id')
        batch_op.drop_column('notes')
        batch_op.drop_column('source')
        batch_op.drop_column('recurring_rule_id')

    op.drop_table('recurring_rules')
