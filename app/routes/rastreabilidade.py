"""
Rotas de rastreabilidade e histórico
"""
from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.database import get_db
from app.models import Movimentacao, Protocolo, Lote, Caixa
from app.templates_config import templates

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def historico(request: Request, db: Session = Depends(get_db)):
    """Página de histórico e rastreabilidade"""
    # Buscar últimas movimentações
    movimentacoes = db.query(Movimentacao).order_by(desc(Movimentacao.data_movimentacao)).limit(100).all()
    
    # Estatísticas
    total_movimentacoes = db.query(Movimentacao).count()
    
    context = {
        "request": request,
        "movimentacoes": movimentacoes,
        "total_movimentacoes": total_movimentacoes
    }
    
    return templates.TemplateResponse("rastreabilidade/historico.html", context)

@router.get("/protocolo/{protocolo_id}", response_class=HTMLResponse)
async def rastrear_protocolo(protocolo_id: int, request: Request, db: Session = Depends(get_db)):
    """Rastreia histórico completo de um protocolo"""
    protocolo = db.query(Protocolo).filter(Protocolo.id == protocolo_id).first()
    if not protocolo:
        raise HTTPException(status_code=404, detail="Protocolo não encontrado")
    
    # Buscar todas as movimentações relacionadas
    movimentacoes = db.query(Movimentacao).filter(
        Movimentacao.entidade_tipo == "protocolo",
        Movimentacao.entidade_id == protocolo_id
    ).order_by(desc(Movimentacao.data_movimentacao)).all()
    
    context = {
        "request": request,
        "protocolo": protocolo,
        "movimentacoes": movimentacoes
    }
    
    return templates.TemplateResponse("rastreabilidade/protocolo.html", context)

@router.get("/lote/{lote_id}", response_class=HTMLResponse)
async def rastrear_lote(lote_id: int, request: Request, db: Session = Depends(get_db)):
    """Rastreia histórico completo de um lote"""
    lote = db.query(Lote).filter(Lote.id == lote_id).first()
    if not lote:
        raise HTTPException(status_code=404, detail="Lote não encontrado")
    
    # Buscar todas as movimentações relacionadas
    movimentacoes = db.query(Movimentacao).filter(
        Movimentacao.entidade_tipo == "lote",
        Movimentacao.entidade_id == lote_id
    ).order_by(desc(Movimentacao.data_movimentacao)).all()
    
    context = {
        "request": request,
        "lote": lote,
        "movimentacoes": movimentacoes
    }
    
    return templates.TemplateResponse("rastreabilidade/lote.html", context)

@router.get("/caixa/{caixa_id}", response_class=HTMLResponse)
async def rastrear_caixa(caixa_id: int, request: Request, db: Session = Depends(get_db)):
    """Rastreia histórico completo de uma caixa"""
    caixa = db.query(Caixa).filter(Caixa.id == caixa_id).first()
    if not caixa:
        raise HTTPException(status_code=404, detail="Caixa não encontrada")
    
    # Buscar todas as movimentações relacionadas
    movimentacoes = db.query(Movimentacao).filter(
        Movimentacao.entidade_tipo == "caixa",
        Movimentacao.entidade_id == caixa_id
    ).order_by(desc(Movimentacao.data_movimentacao)).all()
    
    context = {
        "request": request,
        "caixa": caixa,
        "movimentacoes": movimentacoes
    }
    
    return templates.TemplateResponse("rastreabilidade/caixa.html", context)

