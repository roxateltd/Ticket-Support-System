"""Add job_number, name, department to tickets

Revision ID: 079c69b4b76c
Revises: f522d65d4c67
Create Date: 2025-12-20 11:14:18.513771

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '079c69b4b76c'
down_revision: Union[str, None] = 'f522d65d4c67'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add new columns to tickets table
    op.add_column('tickets', sa.Column('job_number', sa.String(), nullable=True))
    op.add_column('tickets', sa.Column('name', sa.String(), nullable=True))
    op.add_column('tickets', sa.Column('department', sa.String(), nullable=True))


def downgrade() -> None:
    # Remove columns from tickets table
    op.drop_column('tickets', 'department')
    op.drop_column('tickets', 'name')
    op.drop_column('tickets', 'job_number')
