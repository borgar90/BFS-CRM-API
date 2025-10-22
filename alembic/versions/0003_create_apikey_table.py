"""create apikey table

Revision ID: 0003_create_apikey_table
Revises: 0002_create_contact_table
Create Date: 2025-10-22 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0003_create_apikey_table'
down_revision = '0002_create_contact_table'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'apikey',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('key_id', sa.String(), nullable=False),
        sa.Column('secret', sa.String(), nullable=False),
        sa.Column('name', sa.String(), nullable=True),
        sa.Column('customer_id', sa.Integer(), sa.ForeignKey('customer.id'), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column('revoked', sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade():
    op.drop_table('api_key')
