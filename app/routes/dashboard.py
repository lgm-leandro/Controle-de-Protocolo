"""
Rotas do dashboard
"""
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Protocolo, Lote, Caixa, Usuario
from app.auth import get_current_user_optional
from app.templates_config import templates

router = APIRouter()

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    """Página principal do dashboard"""
    # Estatísticas
    total_protocolos = db.query(func.count(Protocolo.id)).scalar() or 0
    total_lotes = db.query(func.count(Lote.id)).scalar() or 0
    total_caixas = db.query(func.count(Caixa.id)).scalar() or 0
    caixas_abertas = db.query(func.count(Caixa.id)).filter(Caixa.status == "aberta").scalar() or 0
    
    # Lotes recentes
    lotes_recentes = db.query(Lote).order_by(Lote.data_criacao.desc()).limit(10).all()
    
    # Caixas com mais protocolos
    caixas_mais_protocolos = db.query(
        Caixa,
        func.sum(Lote.quantidade_protocolos).label("total")
    ).join(Lote, Caixa.id == Lote.caixa_id)\
     .group_by(Caixa.id)\
     .order_by(func.sum(Lote.quantidade_protocolos).desc())\
     .limit(5).all()
    
    context = {
        "request": request,
        "total_protocolos": total_protocolos,
        "total_lotes": total_lotes,
        "total_caixas": total_caixas,
        "caixas_abertas": caixas_abertas,
        "lotes_recentes": lotes_recentes,
        "caixas_mais_protocolos": caixas_mais_protocolos
    }
    
    return templates.TemplateResponse("dashboard.html", context)

