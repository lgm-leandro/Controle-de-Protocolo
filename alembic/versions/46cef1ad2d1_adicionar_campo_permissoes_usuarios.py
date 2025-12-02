"""adicionar_campo_permissoes_usuarios

Revision ID: 46cef1ad2d1
Revises: 02e9a6ea4eb8
Create Date: 2025-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '46cef1ad2d1'
down_revision = '02e9a6ea4eb8'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Adicionar coluna de permissões (JSON) na tabela usuarios
    op.add_column('usuarios', sa.Column('permissoes', sa.JSON(), nullable=True))


def downgrade() -> None:
    # Remover coluna de permissões
    op.drop_column('usuarios', 'permissoes')

