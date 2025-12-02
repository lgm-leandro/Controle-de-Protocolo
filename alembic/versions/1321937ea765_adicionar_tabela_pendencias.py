"""adicionar_tabela_pendencias

Revision ID: 1321937ea765
Revises: 467925adb7a8
Create Date: 2025-12-01 16:17:12.355220

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '1321937ea765'
down_revision = '467925adb7a8'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Verificar se tabela já existe (pode ter sido criada manualmente)
    from sqlalchemy import inspect
    from alembic import context
    
    bind = context.get_bind()
    inspector = inspect(bind)
    existing_tables = inspector.get_table_names()
    
    if 'pendencias' not in existing_tables:
        # Criar tabela pendencias
        op.create_table(
            'pendencias',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('data', sa.DateTime(), nullable=False),
            sa.Column('unidade', sa.String(length=100), nullable=True),
            sa.Column('atendimento', sa.String(length=50), nullable=False),
            sa.Column('convenio', sa.String(length=100), nullable=False),
            sa.Column('recepcao', sa.String(length=100), nullable=False),
            sa.Column('motivo', sa.String(length=200), nullable=False),
            sa.Column('descricao', sa.Text(), nullable=True),
            sa.Column('valor', sa.Numeric(precision=10, scale=2), nullable=True),
            sa.Column('status', sa.String(length=50), nullable=True),
            sa.Column('data_criacao', sa.DateTime(), nullable=True),
            sa.Column('data_atualizacao', sa.DateTime(), nullable=True),
            sa.Column('usuario_criador_id', sa.Integer(), nullable=False),
            sa.Column('usuario_responsavel_id', sa.Integer(), nullable=True),
            sa.Column('data_resolucao', sa.DateTime(), nullable=True),
            sa.Column('observacoes', sa.Text(), nullable=True),
            sa.ForeignKeyConstraint(['usuario_criador_id'], ['usuarios.id'], ),
            sa.ForeignKeyConstraint(['usuario_responsavel_id'], ['usuarios.id'], ),
            sa.PrimaryKeyConstraint('id')
        )
    
    # Criar índices se não existirem
    try:
        op.create_index(op.f('ix_pendencias_id'), 'pendencias', ['id'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_pendencias_data'), 'pendencias', ['data'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_pendencias_unidade'), 'pendencias', ['unidade'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_pendencias_atendimento'), 'pendencias', ['atendimento'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_pendencias_convenio'), 'pendencias', ['convenio'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_pendencias_motivo'), 'pendencias', ['motivo'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_pendencias_status'), 'pendencias', ['status'], unique=False)
    except:
        pass


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_pendencias_status'), table_name='pendencias')
    op.drop_index(op.f('ix_pendencias_motivo'), table_name='pendencias')
    op.drop_index(op.f('ix_pendencias_convenio'), table_name='pendencias')
    op.drop_index(op.f('ix_pendencias_atendimento'), table_name='pendencias')
    op.drop_index(op.f('ix_pendencias_unidade'), table_name='pendencias')
    op.drop_index(op.f('ix_pendencias_data'), table_name='pendencias')
    op.drop_index(op.f('ix_pendencias_id'), table_name='pendencias')
    # Remover tabela
    op.drop_table('pendencias')

