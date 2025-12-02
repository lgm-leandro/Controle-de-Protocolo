"""Estado inicial do banco de dados

Revision ID: 467925adb7a8
Revises: 
Create Date: 2025-11-28 08:09:07.379529

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '467925adb7a8'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # SQLite não suporta ALTER COLUMN diretamente
    # As tabelas já foram criadas com a estrutura correta via SQLAlchemy
    # Apenas criar índices se não existirem
    try:
        op.create_index(op.f('ix_protocolos_id'), 'protocolos', ['id'], unique=False, if_not_exists=True)
    except:
        pass  # Índice já existe


def downgrade() -> None:
    # SQLite não suporta ALTER COLUMN
    # Apenas remover índices se existirem
    try:
        op.drop_index(op.f('ix_protocolos_id'), table_name='protocolos')
    except:
        pass  # Índice não existe

