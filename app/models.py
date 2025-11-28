"""
Modelos do banco de dados
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Date, Boolean, ForeignKey, JSON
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
    entidade_tipo = Column(String(50))  # protocolo, lote, caixa
    entidade_id = Column(Integer, nullable=False)
    descricao = Column(Text)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    data_movimentacao = Column(DateTime, default=func.now())
    dados_anteriores = Column(JSON, nullable=True)
    dados_novos = Column(JSON, nullable=True)
    
    # Relacionamentos
    usuario = relationship("Usuario", back_populates="movimentacoes")

