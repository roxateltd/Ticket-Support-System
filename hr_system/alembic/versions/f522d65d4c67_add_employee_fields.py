"""Add employee fields

Revision ID: f522d65d4c67
Revises: bd114ee194d0
Create Date: 2025-12-20 11:01:59.349219

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f522d65d4c67'
down_revision: Union[str, None] = 'bd114ee194d0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add new columns to employees table
    op.add_column('employees', sa.Column('phone', sa.String(), nullable=True))
    op.add_column('employees', sa.Column('hire_date', sa.DateTime(timezone=True), nullable=True))
    op.add_column('employees', sa.Column('salary', sa.Numeric(10, 2), nullable=True))
    op.add_column('employees', sa.Column('annual_leave_balance', sa.Integer(), nullable=True, server_default='0'))
    op.add_column('employees', sa.Column('password', sa.String(), nullable=True))


def downgrade() -> None:
    # Remove columns from employees table
    op.drop_column('employees', 'password')
    op.drop_column('employees', 'annual_leave_balance')
    op.drop_column('employees', 'salary')
    op.drop_column('employees', 'hire_date')
    op.drop_column('employees', 'phone')
