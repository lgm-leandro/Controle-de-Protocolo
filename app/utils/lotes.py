"""
Utilitários para geração de números de lotes
"""
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import Lote
import re


def gerar_numero_lote(db: Session, data_criacao: datetime = None) -> str:
    """
    Gera automaticamente o número do próximo lote seguindo o padrão:
    'Lote - X (DD-MM-YY)'
    
    Args:
        db: Sessão do banco de dados
        data_criacao: Data de criação do lote (usa data atual se None)
    
    Returns:
        String com o número do lote gerado
    """
    if data_criacao is None:
        data_criacao = datetime.now()
    
    # Buscar último lote para pegar o próximo número da sequência
    ultimo_lote = db.query(Lote).order_by(Lote.id.desc()).first()
    
    proximo_numero = 1
    if ultimo_lote:
        try:
            # Tentar extrair número do nome do lote
            # Padrão: "Lote - 123 (27-11-25)"
            numeros = re.findall(r'\d+', ultimo_lote.numero)
            if numeros:
                # Pegar o primeiro número encontrado (o número sequencial)
                # Como o padrão pode ter outros números (data), precisamos ser mais específicos
                # O padrão é sempre "Lote - X (...)" então o primeiro número após "Lote -" é o sequencial
                match = re.search(r'Lote\s*-\s*(\d+)', ultimo_lote.numero)
                if match:
                    proximo_numero = int(match.group(1)) + 1
                else:
                    # Fallback: usar o último número encontrado + 1
                    proximo_numero = int(numeros[0]) + 1
            else:
                # Se não conseguiu extrair, usar ID do último lote + 1
                proximo_numero = ultimo_lote.id + 1
        except:
            # Em caso de erro, usar ID do último lote + 1
            proximo_numero = ultimo_lote.id + 1
    
    # Formatar data: DD-MM-YY
    data_formatada = data_criacao.strftime('%d-%m-%y')
    
    # Gerar número do lote: "Lote - X (DD-MM-YY)"
    numero_lote = f"Lote - {proximo_numero} ({data_formatada})"
    
    # Verificar se já existe (improvável, mas possível em caso de criação simultânea)
    lote_existente = db.query(Lote).filter(Lote.numero == numero_lote).first()
    contador = 0
    while lote_existente and contador < 100:  # Limite de segurança
        proximo_numero += 1
        numero_lote = f"Lote - {proximo_numero} ({data_formatada})"
        lote_existente = db.query(Lote).filter(Lote.numero == numero_lote).first()
        contador += 1
    
    return numero_lote

