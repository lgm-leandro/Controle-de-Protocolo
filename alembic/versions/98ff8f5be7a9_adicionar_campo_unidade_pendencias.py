"""adicionar_campo_unidade_pendencias

Revision ID: 98ff8f5be7a9
Revises: 1321937ea765
Create Date: 2025-12-02 08:08:53.928591

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '98ff8f5be7a9'
down_revision = '1321937ea765'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Adicionar coluna unidade na tabela pendencias
    op.add_column('pendencias', sa.Column('unidade', sa.String(length=100), nullable=True))
    op.create_index(op.f('ix_pendencias_unidade'), 'pendencias', ['unidade'], unique=False)


def downgrade() -> None:
    # Remover índice e coluna
    op.drop_index(op.f('ix_pendencias_unidade'), table_name='pendencias')
    op.drop_column('pendencias', 'unidade')

