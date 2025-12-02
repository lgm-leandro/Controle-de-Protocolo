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
    # Verificar se coluna já existe (pode ter sido criada manualmente)
    from sqlalchemy import inspect
    from alembic import context
    
    bind = context.get_bind()
    inspector = inspect(bind)
    
    # Verificar se a tabela existe e se a coluna já existe
    if 'usuarios' in inspector.get_table_names():
        existing_columns = [col['name'] for col in inspector.get_columns('usuarios')]
        if 'permissoes' not in existing_columns:
            op.add_column('usuarios', sa.Column('permissoes', sa.JSON(), nullable=True))


def downgrade() -> None:
    # Remover coluna de permissões
    op.drop_column('usuarios', 'permissoes')

