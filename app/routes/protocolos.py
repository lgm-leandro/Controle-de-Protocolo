"""
Rotas de protocolos
"""
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import date
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.models import Protocolo, Lote, Movimentacao, Usuario
from app.auth import get_current_user_optional
from app.templates_config import templates

router = APIRouter()

# Modelo para API de cadastro rápido
class ProtocoloRapido(BaseModel):
    codigo_barras: str
    lote_id: int

@router.get("/", response_class=HTMLResponse)
async def listar_protocolos(
    request: Request,
    busca: str = "",
    lote_id: int = None,
    db: Session = Depends(get_db)
):
    """Lista todos os protocolos"""
    query = db.query(Protocolo)
    
    if busca:
        query = query.filter(
            or_(
                Protocolo.codigo_barras.contains(busca),
                Protocolo.numero_protocolo.contains(busca),
                Protocolo.cliente_paciente.contains(busca)
            )
        )
    
    if lote_id:
        query = query.filter(Protocolo.lote_id == lote_id)
    
    protocolos = query.order_by(Protocolo.data_cadastro.desc()).limit(100).all()
    lotes = db.query(Lote).all()
    
    context = {
        "request": request,
        "protocolos": protocolos,
        "lotes": lotes,
        "busca": busca,
        "lote_id": lote_id
    }
    
    return templates.TemplateResponse("protocolos/listar.html", context)

@router.get("/cadastro-rapido", response_class=HTMLResponse)
async def cadastro_rapido_page(
    request: Request, 
    lote_id: int = None,
    db: Session = Depends(get_db)
):
    """Página de cadastro rápido/contínuo de protocolos"""
    from datetime import datetime
    import re
    
    from app.models import Caixa
    
    lotes_abertos = db.query(Lote).filter(Lote.status == "aberto").order_by(Lote.data_criacao.desc()).all()
    caixas_abertas = db.query(Caixa).filter(Caixa.status == "aberta").all()
    lote_selecionado = None
    
    # Se lote_id foi passado, buscar o lote
    if lote_id:
        lote_selecionado = db.query(Lote).filter(Lote.id == lote_id).first()
    
    # Gerar número do próximo lote (apenas para preview)
    from app.utils.lotes import gerar_numero_lote
    numero_lote_sugerido = gerar_numero_lote(db)
    
    context = {
        "request": request,
        "lotes": lotes_abertos,
        "caixas": caixas_abertas,
        "lote_selecionado": lote_selecionado,
        "numero_lote_sugerido": numero_lote_sugerido
    }
    
    return templates.TemplateResponse("protocolos/cadastro_rapido.html", context)

@router.post("/cadastro-rapido/api")
async def cadastro_rapido_api(
    request: Request,
    codigo_barras: str = Form(...),
    lote_id: int = Form(...),
    db: Session = Depends(get_db)
):
    """API para cadastro rápido de protocolo (via AJAX)"""
    from app.auth import get_current_user_from_cookie
    
    # Obter usuário atual
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        admin = db.query(Usuario).filter(Usuario.ativo == True).first()
        if not admin:
            return JSONResponse(
                status_code=401, 
                content={"success": False, "error": "Usuário não autenticado"}
            )
        usuario_atual = admin
    
    # Verificar se lote existe e está aberto
    lote = db.query(Lote).filter(Lote.id == lote_id).first()
    if not lote:
        return JSONResponse(
            status_code=404,
            content={"success": False, "error": "Lote não encontrado"}
        )
    
    if lote.status != "aberto":
        return JSONResponse(
            status_code=400,
            content={"success": False, "error": "Lote está fechado"}
        )
    
    # Verificar se código de barras já existe no MESMO lote
    protocolo_existente_no_lote = db.query(Protocolo).filter(
        Protocolo.codigo_barras == codigo_barras,
        Protocolo.lote_id == lote_id
    ).first()
    
    if protocolo_existente_no_lote:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": f"Este protocolo já está cadastrado neste lote ({lote.numero})"
            }
        )
    
    # Verificar se código existe em outro lote (avisar, mas permitir)
    protocolo_existente_outro_lote = db.query(Protocolo).filter(
        Protocolo.codigo_barras == codigo_barras,
        Protocolo.lote_id != lote_id
    ).first()
    
    if protocolo_existente_outro_lote:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": f"Este protocolo já está cadastrado em outro lote ({protocolo_existente_outro_lote.lote.numero})",
                "protocolo": {
                    "codigo_barras": protocolo_existente_outro_lote.codigo_barras,
                    "lote": protocolo_existente_outro_lote.lote.numero if protocolo_existente_outro_lote.lote else None,
                    "caixa": protocolo_existente_outro_lote.lote.caixa.numero if protocolo_existente_outro_lote.lote and protocolo_existente_outro_lote.lote.caixa else None
                }
            }
        )
    
    # Criar protocolo
    protocolo = Protocolo(
        codigo_barras=codigo_barras,
        lote_id=lote.id,
        usuario_cadastro_id=usuario_atual.id
    )
    
    db.add(protocolo)
    db.flush()
    
    # Atualizar contador do lote
    lote.quantidade_protocolos = (lote.quantidade_protocolos or 0) + 1
    
    # Registrar movimentação
    movimentacao = Movimentacao(
        tipo="protocolo_cadastrado",
        entidade_tipo="protocolo",
        entidade_id=protocolo.id,
        descricao=f"Protocolo {codigo_barras} cadastrado no lote {lote.numero}",
        usuario_id=usuario_atual.id,
        dados_novos={"codigo_barras": codigo_barras, "lote_id": lote.id}
    )
    db.add(movimentacao)
    
    db.commit()
    db.refresh(protocolo)
    
    return {
        "success": True,
        "protocolo": {
            "id": protocolo.id,
            "codigo_barras": protocolo.codigo_barras,
            "data_cadastro": protocolo.data_cadastro.strftime("%d/%m/%Y %H:%M:%S") if protocolo.data_cadastro else None,
            "usuario": usuario_atual.nome
        },
        "lote": {
            "id": lote.id,
            "numero": lote.numero,
            "quantidade_protocolos": lote.quantidade_protocolos
        }
    }

@router.post("/{protocolo_id}/excluir")
async def excluir_protocolo(
    protocolo_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    """Exclui um protocolo"""
    from app.auth import get_current_user_from_cookie
    
    # Obter usuário atual
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        admin = db.query(Usuario).filter(Usuario.ativo == True).first()
        if not admin:
            raise HTTPException(status_code=401, detail="Nenhum usuário ativo encontrado no sistema")
        usuario_atual = admin
    
    # Buscar protocolo
    protocolo = db.query(Protocolo).filter(Protocolo.id == protocolo_id).first()
    if not protocolo:
        raise HTTPException(status_code=404, detail="Protocolo não encontrado")
    
    # Salvar informações para registro
    codigo_barras = protocolo.codigo_barras
    lote_id = protocolo.lote_id
    lote = protocolo.lote
    lote_numero = lote.numero if lote else 'N/A'
    
    # Registrar movimentação ANTES de deletar
    movimentacao = Movimentacao(
        tipo="protocolo_excluido",
        entidade_tipo="protocolo",
        entidade_id=protocolo_id,
        descricao=f"Protocolo {codigo_barras} excluído do lote {lote_numero}",
        usuario_id=usuario_atual.id,
        dados_anteriores={"codigo_barras": codigo_barras, "lote_id": lote_id}
    )
    db.add(movimentacao)
    
    # Deletar protocolo
    db.delete(protocolo)
    
    # Atualizar contador do lote
    if lote:
        lote.quantidade_protocolos = max(0, (lote.quantidade_protocolos or 0) - 1)
    
    db.commit()
    
    return RedirectResponse(url=f"/protocolos/?lote_id={lote_id}" if lote_id else "/protocolos/", status_code=302)

@router.delete("/{protocolo_id}/excluir/api")
async def excluir_protocolo_api(
    protocolo_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    """API para excluir protocolo via AJAX"""
    from app.auth import get_current_user_from_cookie
    
    # Obter usuário atual
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        admin = db.query(Usuario).filter(Usuario.ativo == True).first()
        if not admin:
            return JSONResponse(
                status_code=401,
                content={"success": False, "error": "Nenhum usuário ativo encontrado"}
            )
        usuario_atual = admin
    
    # Buscar protocolo
    protocolo = db.query(Protocolo).filter(Protocolo.id == protocolo_id).first()
    if not protocolo:
        return JSONResponse(
            status_code=404,
            content={"success": False, "error": "Protocolo não encontrado"}
        )
    
    # Salvar informações
    codigo_barras = protocolo.codigo_barras
    lote_id = protocolo.lote_id
    lote = protocolo.lote
    lote_numero = lote.numero if lote else 'N/A'
    
    # Registrar movimentação
    movimentacao = Movimentacao(
        tipo="protocolo_excluido",
        entidade_tipo="protocolo",
        entidade_id=protocolo_id,
        descricao=f"Protocolo {codigo_barras} excluído do lote {lote_numero}",
        usuario_id=usuario_atual.id,
        dados_anteriores={"codigo_barras": codigo_barras, "lote_id": lote_id}
    )
    db.add(movimentacao)
    
    # Deletar protocolo
    db.delete(protocolo)
    
    # Atualizar contador do lote
    if lote:
        lote.quantidade_protocolos = max(0, (lote.quantidade_protocolos or 0) - 1)
    
    db.commit()
    
    return {
        "success": True,
        "message": f"Protocolo {codigo_barras} excluído com sucesso",
        "lote": {
            "id": lote.id if lote else None,
            "quantidade_protocolos": lote.quantidade_protocolos if lote else 0
        }
    }

@router.get("/buscar/{codigo_barras}")
async def buscar_protocolo(codigo_barras: str, db: Session = Depends(get_db)):
    """Busca protocolo por código de barras (API)"""
    protocolo = db.query(Protocolo).filter(Protocolo.codigo_barras == codigo_barras).first()
    
    if not protocolo:
        return JSONResponse(status_code=404, content={"error": "Protocolo não encontrado"})
    
    return {
        "id": protocolo.id,
        "codigo_barras": protocolo.codigo_barras,
        "numero_protocolo": protocolo.numero_protocolo,
        "cliente_paciente": protocolo.cliente_paciente,
        "data_atendimento": str(protocolo.data_atendimento) if protocolo.data_atendimento else None,
        "data_cadastro": protocolo.data_cadastro.strftime("%d/%m/%Y %H:%M:%S") if protocolo.data_cadastro else None,
        "usuario_cadastro": protocolo.usuario_cadastro.nome if protocolo.usuario_cadastro else None,
        "lote": {
            "id": protocolo.lote.id,
            "numero": protocolo.lote.numero
        },
        "caixa": {
            "id": protocolo.lote.caixa.id if protocolo.lote.caixa else None,
            "numero": protocolo.lote.caixa.numero if protocolo.lote.caixa else None,
            "localizacao": protocolo.lote.caixa.localizacao_fisica if protocolo.lote.caixa and protocolo.lote.caixa.localizacao_fisica else None
        }
    }

@router.get("/pesquisar", response_class=HTMLResponse)
async def pesquisar_protocolo_page(request: Request):
    """Página de pesquisa de protocolos"""
    context = {"request": request}
    return templates.TemplateResponse("protocolos/pesquisar.html", context)
