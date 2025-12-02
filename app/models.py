"""
Modelos do banco de dados
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Date, Boolean, ForeignKey, JSON, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from datetime import datetime


class Usuario(Base):
    """Modelo de usuário do sistema"""
    __tablename__ = "usuarios"
    
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    login = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=True)  # Opcional
    senha_hash = Column(String(255), nullable=False)
    ativo = Column(Boolean, default=True)
    data_criacao = Column(DateTime, default=func.now())
    permissoes = Column(JSON, nullable=True)  # JSON com permissões de acesso aos menus
    
    def get_permissoes_dict(self):
        """Retorna permissões como dicionário, tratando erros de parsing"""
        import json
        if self.permissoes is None:
            return {}
        if isinstance(self.permissoes, dict):
            return self.permissoes
        if isinstance(self.permissoes, str):
            try:
                return json.loads(self.permissoes)
            except (json.JSONDecodeError, TypeError):
                return {}
        return {}
    
    # Relacionamentos
    lotes_criados = relationship("Lote", back_populates="usuario_criador", foreign_keys="Lote.usuario_criador_id")
    protocolos_cadastrados = relationship("Protocolo", back_populates="usuario_cadastro")
    movimentacoes = relationship("Movimentacao", back_populates="usuario")


class Caixa(Base):
    """Modelo de caixa física"""
    __tablename__ = "caixas"
    
    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(50), unique=True, index=True, nullable=False)
    descricao = Column(Text)
    localizacao_fisica = Column(String(200))  # Ex: "Prateleira A-05"
    capacidade_maxima = Column(Integer, default=100)
    status = Column(String(20), default="aberta")  # aberta, fechada, arquivada
    data_criacao = Column(DateTime, default=func.now())
    data_fechamento = Column(DateTime, nullable=True)
    observacoes = Column(Text)
    
    # Relacionamentos
    lotes = relationship("Lote", back_populates="caixa")
    
    @property
    def quantidade_lotes(self):
        return len(self.lotes) if self.lotes else 0
    
    @property
    def quantidade_protocolos(self):
        total = 0
        for lote in self.lotes:
            total += lote.quantidade_protocolos
        return total


class Lote(Base):
    """Modelo de lote de protocolos"""
    __tablename__ = "lotes"
    
    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(100), unique=True, index=True, nullable=False)
    data_criacao = Column(DateTime, default=func.now())
    data_fechamento = Column(DateTime, nullable=True)
    usuario_criador_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    caixa_id = Column(Integer, ForeignKey("caixas.id"), nullable=True)
    status = Column(String(20), default="aberto")  # aberto, fechado
    quantidade_protocolos = Column(Integer, default=0)
    descricao = Column(Text, nullable=True)  # Descrição livre do lote
    observacoes = Column(Text)
    
    # Relacionamentos
    usuario_criador = relationship("Usuario", back_populates="lotes_criados", foreign_keys=[usuario_criador_id])
    caixa = relationship("Caixa", back_populates="lotes")
    protocolos = relationship("Protocolo", back_populates="lote", cascade="all, delete-orphan")


class Protocolo(Base):
    """Modelo de protocolo individual"""
    __tablename__ = "protocolos"
    
    id = Column(Integer, primary_key=True, index=True)
    codigo_barras = Column(String(100), index=True, nullable=False)  # Permite duplicatas
    numero_protocolo = Column(String(100), index=True)
    data_atendimento = Column(DateTime, nullable=True)  # Agora com data e hora
    cliente_paciente = Column(String(200))
    observacoes = Column(Text)
    lote_id = Column(Integer, ForeignKey("lotes.id"), nullable=False)
    data_cadastro = Column(DateTime, default=func.now())
    usuario_cadastro_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    
    # Relacionamentos
    lote = relationship("Lote", back_populates="protocolos")
    usuario_cadastro = relationship("Usuario", back_populates="protocolos_cadastrados")


class Movimentacao(Base):
    """Modelo de histórico/auditoria de movimentações"""
    __tablename__ = "movimentacoes"
    
    id = Column(Integer, primary_key=True, index=True)
    tipo = Column(String(50), nullable=False)  # protocolo_cadastrado, lote_criado, caixa_fechada, etc.
    entidade_tipo = Column(String(50))  # protocolo, lote, caixa, pendencia
    entidade_id = Column(Integer, nullable=False)
    descricao = Column(Text)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    data_movimentacao = Column(DateTime, default=func.now())
    dados_anteriores = Column(JSON, nullable=True)
    dados_novos = Column(JSON, nullable=True)
    
    # Relacionamentos
    usuario = relationship("Usuario", back_populates="movimentacoes")


class Pendencia(Base):
    """Modelo de pendência administrativa"""
    __tablename__ = "pendencias"
    
    id = Column(Integer, primary_key=True, index=True)
    data = Column(DateTime, nullable=False, index=True)  # Data do atendimento
    unidade = Column(String(100), nullable=True, index=True)  # Unidade/Filial
    atendimento = Column(String(50), nullable=False, index=True)  # Número do atendimento (ex: "14-8173")
    convenio = Column(String(100), nullable=False, index=True)  # Plano de saúde (ex: "Unimed", "SC Saude")
    recepcao = Column(String(100), nullable=False)  # Nome da recepcionista
    motivo = Column(String(200), nullable=False, index=True)  # Motivo da pendência
    descricao = Column(Text, nullable=True)  # Descrição adicional
    valor = Column(Numeric(10, 2), nullable=True)  # Valor monetário em R$
    status = Column(String(50), default="pendente", index=True)  # pendente, em_andamento, resolvida, cancelada
    
    # Rastreabilidade
    data_criacao = Column(DateTime, default=func.now())
    data_atualizacao = Column(DateTime, default=func.now(), onupdate=func.now())
    usuario_criador_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    usuario_responsavel_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)  # Quem está resolvendo
    data_resolucao = Column(DateTime, nullable=True)  # Data em que foi resolvida
    observacoes = Column(Text, nullable=True)  # Observações gerais
    
    # Relacionamentos
    usuario_criador = relationship("Usuario", foreign_keys=[usuario_criador_id])
    usuario_responsavel = relationship("Usuario", foreign_keys=[usuario_responsavel_id])


class CobrancaParticular(Base):
    """Modelo de cobrança particular"""
    __tablename__ = "cobrancas_particulares"
    
    id = Column(Integer, primary_key=True, index=True)
    data = Column(DateTime, nullable=False, index=True)  # Data do atendimento
    unidade = Column(String(100), nullable=True, index=True)  # Unidade/Filial
    atendimento = Column(String(50), nullable=False, index=True)  # Número do atendimento
    convenio = Column(String(100), nullable=False, index=True)  # Plano de saúde
    motivo = Column(String(200), nullable=False, index=True)  # Motivo da cobrança
    descricao = Column(Text, nullable=True)  # Descrição adicional
    valor = Column(Numeric(10, 2), nullable=True)  # Valor monetário em R$
    status = Column(String(50), default="pendente", index=True)  # pendente, em_andamento, resolvida, cancelada
    
    # Rastreabilidade
    data_criacao = Column(DateTime, default=func.now())
    data_atualizacao = Column(DateTime, default=func.now(), onupdate=func.now())
    usuario_criador_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    usuario_responsavel_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)  # Quem está resolvendo
    data_resolucao = Column(DateTime, nullable=True)  # Data em que foi resolvida
    observacoes = Column(Text, nullable=True)  # Observações gerais
    
    # Relacionamentos
    usuario_criador = relationship("Usuario", foreign_keys=[usuario_criador_id])
    usuario_responsavel = relationship("Usuario", foreign_keys=[usuario_responsavel_id])
    historico_atendimentos = relationship("CobrancaHistorico", back_populates="cobranca", cascade="all, delete-orphan")


class CobrancaHistorico(Base):
    """Modelo de histórico de atendimento para cobranças particulares"""
    __tablename__ = "cobrancas_historicos"
    
    id = Column(Integer, primary_key=True, index=True)
    cobranca_id = Column(Integer, ForeignKey("cobrancas_particulares.id"), nullable=False)
    anotacao = Column(Text, nullable=False)  # Texto da anotação
    data_criacao = Column(DateTime, default=func.now(), nullable=False, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    
    # Relacionamentos
    cobranca = relationship("CobrancaParticular", back_populates="historico_atendimentos")
    usuario = relationship("Usuario")

