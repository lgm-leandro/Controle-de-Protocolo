"""adicionar_tabelas_cobrancas_particulares

Revision ID: 02e9a6ea4eb8
Revises: 98ff8f5be7a9
Create Date: 2025-12-02 08:19:49.006607

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '02e9a6ea4eb8'
down_revision = '98ff8f5be7a9'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Verificar se tabelas já existem (podem ter sido criadas manualmente)
    from sqlalchemy import inspect
    from alembic import context
    
    bind = context.get_bind()
    inspector = inspect(bind)
    existing_tables = inspector.get_table_names()
    
    # Criar tabela cobrancas_particulares
    if 'cobrancas_particulares' not in existing_tables:
        op.create_table(
            'cobrancas_particulares',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('data', sa.DateTime(), nullable=False),
            sa.Column('unidade', sa.String(length=100), nullable=True),
            sa.Column('atendimento', sa.String(length=50), nullable=False),
            sa.Column('convenio', sa.String(length=100), nullable=False),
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
        op.create_index(op.f('ix_cobrancas_particulares_id'), 'cobrancas_particulares', ['id'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_cobrancas_particulares_data'), 'cobrancas_particulares', ['data'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_cobrancas_particulares_unidade'), 'cobrancas_particulares', ['unidade'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_cobrancas_particulares_atendimento'), 'cobrancas_particulares', ['atendimento'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_cobrancas_particulares_convenio'), 'cobrancas_particulares', ['convenio'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_cobrancas_particulares_motivo'), 'cobrancas_particulares', ['motivo'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_cobrancas_particulares_status'), 'cobrancas_particulares', ['status'], unique=False)
    except:
        pass
    
    # Criar tabela cobrancas_historicos
    if 'cobrancas_historicos' not in existing_tables:
        op.create_table(
            'cobrancas_historicos',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('cobranca_id', sa.Integer(), nullable=False),
            sa.Column('anotacao', sa.Text(), nullable=False),
            sa.Column('data_criacao', sa.DateTime(), nullable=False),
            sa.Column('usuario_id', sa.Integer(), nullable=False),
            sa.ForeignKeyConstraint(['cobranca_id'], ['cobrancas_particulares.id'], ),
            sa.ForeignKeyConstraint(['usuario_id'], ['usuarios.id'], ),
            sa.PrimaryKeyConstraint('id')
        )
    
    # Criar índices se não existirem
    try:
        op.create_index(op.f('ix_cobrancas_historicos_id'), 'cobrancas_historicos', ['id'], unique=False)
    except:
        pass
    try:
        op.create_index(op.f('ix_cobrancas_historicos_data_criacao'), 'cobrancas_historicos', ['data_criacao'], unique=False)
    except:
        pass


def downgrade() -> None:
    # Remover índices e tabelas
    op.drop_index(op.f('ix_cobrancas_historicos_data_criacao'), table_name='cobrancas_historicos')
    op.drop_index(op.f('ix_cobrancas_historicos_id'), table_name='cobrancas_historicos')
    op.drop_table('cobrancas_historicos')
    
    op.drop_index(op.f('ix_cobrancas_particulares_status'), table_name='cobrancas_particulares')
    op.drop_index(op.f('ix_cobrancas_particulares_motivo'), table_name='cobrancas_particulares')
    op.drop_index(op.f('ix_cobrancas_particulares_convenio'), table_name='cobrancas_particulares')
    op.drop_index(op.f('ix_cobrancas_particulares_atendimento'), table_name='cobrancas_particulares')
    op.drop_index(op.f('ix_cobrancas_particulares_unidade'), table_name='cobrancas_particulares')
    op.drop_index(op.f('ix_cobrancas_particulares_data'), table_name='cobrancas_particulares')
    op.drop_index(op.f('ix_cobrancas_particulares_id'), table_name='cobrancas_particulares')
    op.drop_table('cobrancas_particulares')

