"""0006_remove_paypal_columns

Revision ID: 0006
Revises: 0005
Create Date: 2026-11-29

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '0006'
down_revision: Union[str, None] = '0005'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("UPDATE transactions SET source = 'manual' WHERE source = 'paypal'")
    with op.batch_alter_table('transactions') as batch_op:
        batch_op.drop_index('ix_transactions_paypal_capture_id')
        batch_op.drop_index('ix_transactions_paypal_order_id')
        batch_op.drop_column('paypal_capture_id')
        batch_op.drop_column('paypal_order_id')


def downgrade() -> None:
    with op.batch_alter_table('transactions') as batch_op:
        batch_op.add_column(sa.Column('paypal_order_id', sa.String(length=128), nullable=True))
        batch_op.add_column(sa.Column('paypal_capture_id', sa.String(length=128), nullable=True))
        batch_op.create_index('ix_transactions_paypal_order_id', ['paypal_order_id'])
        batch_op.create_index('ix_transactions_paypal_capture_id', ['paypal_capture_id'], unique=True)
