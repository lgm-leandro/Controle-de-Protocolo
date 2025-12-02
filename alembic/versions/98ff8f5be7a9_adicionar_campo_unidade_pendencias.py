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
    # Verificar se coluna já existe (pode ter sido criada com a tabela)
    from sqlalchemy import inspect
    from alembic import context
    
    bind = context.get_bind()
    inspector = inspect(bind)
    
    # Verificar se a tabela existe e se a coluna já existe
    if 'pendencias' in inspector.get_table_names():
        existing_columns = [col['name'] for col in inspector.get_columns('pendencias')]
        if 'unidade' not in existing_columns:
            op.add_column('pendencias', sa.Column('unidade', sa.String(length=100), nullable=True))
    
    # Criar índice se não existir
    try:
        op.create_index(op.f('ix_pendencias_unidade'), 'pendencias', ['unidade'], unique=False)
    except:
        pass


def downgrade() -> None:
    # Remover índice e coluna
    op.drop_index(op.f('ix_pendencias_unidade'), table_name='pendencias')
    op.drop_column('pendencias', 'unidade')

