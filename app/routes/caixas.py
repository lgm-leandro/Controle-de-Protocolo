"""
Rotas de caixas
"""
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models import Caixa, Lote, Movimentacao, Usuario
from app.auth import get_current_user_optional
from app.templates_config import templates

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def listar_caixas(
    request: Request,
    status_filter: str = "",
    db: Session = Depends(get_db)
):
    """Lista todas as caixas"""
    query = db.query(Caixa)
    
    if status_filter:
        query = query.filter(Caixa.status == status_filter)
    
    caixas = query.order_by(Caixa.data_criacao.desc()).all()
    
    # Calcular estatísticas para cada caixa
    for caixa in caixas:
        caixa.quantidade_lotes = len(caixa.lotes) if caixa.lotes else 0
        caixa.quantidade_protocolos = sum(
            lote.quantidade_protocolos for lote in caixa.lotes
        ) if caixa.lotes else 0
    
    context = {
        "request": request,
        "caixas": caixas,
        "status_filter": status_filter
    }
    
    return templates.TemplateResponse("caixas/listar.html", context)

@router.get("/criar", response_class=HTMLResponse)
async def criar_caixa_page(request: Request):
    """Página de criação de caixa"""
    context = {"request": request}
    return templates.TemplateResponse("caixas/criar.html", context)

@router.post("/criar")
async def criar_caixa(
    request: Request,
    numero: str = Form(...),
    descricao: str = Form(""),
    localizacao_fisica: str = Form(""),
    capacidade_maxima: int = Form(100),
    observacoes: str = Form(""),
    db: Session = Depends(get_db)
):
    """Cria nova caixa"""
    from app.auth import get_current_user_from_cookie
    
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        # Fallback: usar primeiro admin ativo
        admin = db.query(Usuario).filter(Usuario.ativo == True).first()
        if not admin:
            raise HTTPException(status_code=401, detail="Nenhum usuário ativo encontrado no sistema")
        usuario_atual = admin
    
    # Verificar se número já existe
    caixa_existente = db.query(Caixa).filter(Caixa.numero == numero).first()
    if caixa_existente:
        raise HTTPException(status_code=400, detail="Número de caixa já existe")
    
    # Criar caixa
    caixa = Caixa(
        numero=numero,
        descricao=descricao or None,
        localizacao_fisica=localizacao_fisica or None,
        capacidade_maxima=capacidade_maxima,
        observacoes=observacoes or None,
        status="aberta"
    )
    
    db.add(caixa)
    db.flush()  # Obter o ID da caixa antes de criar movimentação
    
    # Registrar movimentação
    movimentacao = Movimentacao(
        tipo="caixa_criada",
        entidade_tipo="caixa",
        entidade_id=caixa.id,
        descricao=f"Caixa {numero} criada",
        usuario_id=usuario_atual.id,
        dados_novos={"numero": numero, "localizacao": localizacao_fisica}
    )
    db.add(movimentacao)
    
    db.commit()
    db.refresh(caixa)
    
    return RedirectResponse(url="/caixas/", status_code=302)

@router.post("/{caixa_id}/fechar")
async def fechar_caixa(caixa_id: int, request: Request, db: Session = Depends(get_db)):
    """Fecha uma caixa"""
    from app.auth import get_current_user_from_cookie
    
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        # Fallback: usar primeiro admin ativo
        admin = db.query(Usuario).filter(Usuario.ativo == True).first()
        if not admin:
            raise HTTPException(status_code=401, detail="Nenhum usuário ativo encontrado no sistema")
        usuario_atual = admin
    
    caixa = db.query(Caixa).filter(Caixa.id == caixa_id).first()
    if not caixa:
        raise HTTPException(status_code=404, detail="Caixa não encontrada")
    
    if caixa.status == "fechada":
        raise HTTPException(status_code=400, detail="Caixa já está fechada")
    
    # Verificar se há lotes abertos
    lotes_abertos = [lote for lote in caixa.lotes if lote.status == "aberto"]
    if lotes_abertos:
        raise HTTPException(
            status_code=400,
            detail=f"Caixa possui {len(lotes_abertos)} lote(s) aberto(s). Feche os lotes antes."
        )
    
    caixa.status = "fechada"
    caixa.data_fechamento = datetime.now()
    
    # Registrar movimentação
    movimentacao = Movimentacao(
        tipo="caixa_fechada",
        entidade_tipo="caixa",
        entidade_id=caixa.id,
        descricao=f"Caixa {caixa.numero} fechada",
        usuario_id=usuario_atual.id,
        dados_anteriores={"status": "aberta"},
        dados_novos={"status": "fechada", "data_fechamento": str(caixa.data_fechamento)}
    )
    db.add(movimentacao)
    
    db.commit()
    
    return RedirectResponse(url="/caixas/", status_code=302)

@router.get("/{caixa_id}", response_class=HTMLResponse)
async def detalhes_caixa(caixa_id: int, request: Request, db: Session = Depends(get_db)):
    """Detalhes de uma caixa"""
    from app.models import Movimentacao
    from sqlalchemy import desc
    
    caixa = db.query(Caixa).filter(Caixa.id == caixa_id).first()
    if not caixa:
        raise HTTPException(status_code=404, detail="Caixa não encontrada")
    
    # Buscar movimentações da caixa
    movimentacoes = db.query(Movimentacao).filter(
        Movimentacao.entidade_tipo == "caixa",
        Movimentacao.entidade_id == caixa_id
    ).order_by(desc(Movimentacao.data_movimentacao)).all()
    
    context = {
        "request": request,
        "caixa": caixa,
        "lotes": caixa.lotes,
        "movimentacoes": movimentacoes
    }
    
    return templates.TemplateResponse("caixas/detalhes.html", context)

