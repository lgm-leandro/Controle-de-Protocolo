"""
Rotas de lotes
"""
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from typing import Optional
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, StreamingResponse
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models import Lote, Caixa, Protocolo, Movimentacao, Usuario
from app.auth import get_current_user_optional
from app.templates_config import templates
from app.utils.lotes import gerar_numero_lote
from app.utils.etiquetas import gerar_etiqueta_lote_pdf

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def listar_lotes(
    request: Request,
    status_filter: str = "",
    db: Session = Depends(get_db)
):
    """Lista todos os lotes"""
    query = db.query(Lote)
    
    if status_filter:
        query = query.filter(Lote.status == status_filter)
    
    lotes = query.order_by(Lote.data_criacao.desc()).all()
    caixas = db.query(Caixa).filter(Caixa.status == "aberta").all()
    
    context = {
        "request": request,
        "lotes": lotes,
        "caixas": caixas,
        "status_filter": status_filter
    }
    
    return templates.TemplateResponse("lotes/listar.html", context)

@router.get("/criar", response_class=HTMLResponse)
async def criar_lote_page(request: Request, db: Session = Depends(get_db)):
    """Página de criação de lote"""
    caixas_abertas = db.query(Caixa).filter(Caixa.status == "aberta").all()
    
    # Gerar número do próximo lote (apenas para exibição)
    numero_lote = gerar_numero_lote(db)
    
    context = {
        "request": request,
        "caixas": caixas_abertas,
        "numero_lote": numero_lote
    }
    
    return templates.TemplateResponse("lotes/criar.html", context)

@router.post("/criar/api")
async def criar_lote_api(
    request: Request,
    caixa_id: Optional[str] = Form(None),
    descricao: str = Form(""),
    observacoes: str = Form(""),
    db: Session = Depends(get_db)
):
    """API para criar novo lote via AJAX (retorna JSON)"""
    from app.auth import get_current_user_from_cookie
    
    # Gerar número do lote automaticamente
    numero = gerar_numero_lote(db)
    
    # Verificar caixa se fornecida
    caixa = None
    caixa_id_int = None
    if caixa_id and str(caixa_id).strip():
        try:
            caixa_id_int = int(str(caixa_id).strip())
        except (ValueError, AttributeError):
            return JSONResponse(
                status_code=400,
                content={"success": False, "error": "ID de caixa inválido"}
            )
    
    if caixa_id_int:
        caixa = db.query(Caixa).filter(Caixa.id == caixa_id_int).first()
        if not caixa:
            return JSONResponse(
                status_code=404,
                content={"success": False, "error": "Caixa não encontrada"}
            )
        if caixa.status != "aberta":
            return JSONResponse(
                status_code=400,
                content={"success": False, "error": "Caixa está fechada"}
            )
    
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
    
    # Gerar número do lote automaticamente
    numero = gerar_numero_lote(db)
    
    # Criar lote
    lote = Lote(
        numero=numero,
        usuario_criador_id=usuario_atual.id,
        caixa_id=caixa_id_int,
        observacoes=observacoes or None,
        status="aberto"
    )
    
    db.add(lote)
    db.flush()  # Obter o ID do lote antes de criar movimentação
    
    # Registrar movimentação
    movimentacao = Movimentacao(
        tipo="lote_criado",
        entidade_tipo="lote",
        entidade_id=lote.id,
        descricao=f"Lote {numero} criado",
        usuario_id=usuario_atual.id,
        dados_novos={"numero": numero, "caixa_id": caixa_id_int}
    )
    db.add(movimentacao)
    
    db.commit()
    db.refresh(lote)
    
    return {
        "success": True,
        "lote": {
            "id": lote.id,
            "numero": lote.numero,
            "quantidade_protocolos": lote.quantidade_protocolos,
            "status": lote.status,
            "descricao": lote.descricao or ""
        }
    }

@router.post("/criar")
async def criar_lote(
    request: Request,
    caixa_id: Optional[str] = Form(None),
    descricao: str = Form(""),
    observacoes: str = Form(""),
    db: Session = Depends(get_db)
):
    """Cria novo lote"""
    from app.auth import get_current_user_from_cookie
    
    # Verificar caixa se fornecida
    caixa = None
    caixa_id_int = None
    if caixa_id and str(caixa_id).strip():
        try:
            caixa_id_int = int(str(caixa_id).strip())
        except (ValueError, AttributeError):
            raise HTTPException(status_code=400, detail="ID de caixa inválido")
    
    if caixa_id_int:
        caixa = db.query(Caixa).filter(Caixa.id == caixa_id_int).first()
        if not caixa:
            raise HTTPException(status_code=404, detail="Caixa não encontrada")
        if caixa.status != "aberta":
            raise HTTPException(status_code=400, detail="Caixa está fechada")
    
    # Obter usuário atual
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        # Se não houver usuário, criar com o primeiro admin ativo
        admin = db.query(Usuario).filter(Usuario.ativo == True).first()
        if not admin:
            raise HTTPException(status_code=401, detail="Nenhum usuário ativo encontrado no sistema")
        usuario_atual = admin
    
    # Gerar número do lote automaticamente
    numero = gerar_numero_lote(db)
    
    # Criar lote
    lote = Lote(
        numero=numero,
        usuario_criador_id=usuario_atual.id,
        caixa_id=caixa_id_int,
        observacoes=observacoes or None,
        status="aberto"
    )
    
    db.add(lote)
    db.flush()  # Obter o ID do lote antes de criar movimentação
    
    # Registrar movimentação
    movimentacao = Movimentacao(
        tipo="lote_criado",
        entidade_tipo="lote",
        entidade_id=lote.id,
        descricao=f"Lote {numero} criado",
        usuario_id=usuario_atual.id,
        dados_novos={"numero": numero, "caixa_id": caixa_id_int}
    )
    db.add(movimentacao)
    
    db.commit()
    db.refresh(lote)
    
    # Carregar relacionamentos
    if lote.caixa_id:
        lote.caixa = db.query(Caixa).filter(Caixa.id == lote.caixa_id).first()
    if lote.usuario_criador_id:
        lote.usuario_criador = db.query(Usuario).filter(Usuario.id == lote.usuario_criador_id).first()
    
    return RedirectResponse(url=f"/lotes/{lote.id}/etiqueta", status_code=302)

@router.post("/{lote_id}/fechar")
async def fechar_lote(lote_id: int, request: Request, db: Session = Depends(get_db)):
    """Fecha um lote"""
    from app.auth import get_current_user_from_cookie
    
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        # Fallback: usar primeiro admin ativo
        admin = db.query(Usuario).filter(Usuario.ativo == True).first()
        if not admin:
            raise HTTPException(status_code=401, detail="Nenhum usuário ativo encontrado no sistema")
        usuario_atual = admin
    
    lote = db.query(Lote).filter(Lote.id == lote_id).first()
    if not lote:
        raise HTTPException(status_code=404, detail="Lote não encontrado")
    
    if lote.status == "fechado":
        raise HTTPException(status_code=400, detail="Lote já está fechado")
    
    lote.status = "fechado"
    
    # Registrar movimentação
    movimentacao = Movimentacao(
        tipo="lote_fechado",
        entidade_tipo="lote",
        entidade_id=lote.id,
        descricao=f"Lote {lote.numero} fechado",
        usuario_id=usuario_atual.id,
        dados_anteriores={"status": "aberto"},
        dados_novos={"status": "fechado"}
    )
    db.add(movimentacao)
    
    db.commit()
    
    return RedirectResponse(url="/lotes/", status_code=302)

@router.post("/{lote_id}/excluir")
async def excluir_lote(lote_id: int, request: Request, db: Session = Depends(get_db)):
    """Exclui um lote"""
    from app.auth import get_current_user_from_cookie
    
    # Obter usuário atual
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        admin = db.query(Usuario).filter(Usuario.ativo == True).first()
        if not admin:
            raise HTTPException(status_code=401, detail="Nenhum usuário ativo encontrado no sistema")
        usuario_atual = admin
    
    # Buscar lote
    lote = db.query(Lote).filter(Lote.id == lote_id).first()
    if not lote:
        raise HTTPException(status_code=404, detail="Lote não encontrado")
    
    # Verificar se lote tem protocolos
    quantidade_protocolos = db.query(Protocolo).filter(Protocolo.lote_id == lote_id).count()
    
    if quantidade_protocolos > 0:
        raise HTTPException(
            status_code=400,
            detail=f"Não é possível excluir o lote. Ele possui {quantidade_protocolos} protocolo(s). Exclua os protocolos primeiro."
        )
    
    # Salvar informações para registro
    numero_lote = lote.numero
    
    # Registrar movimentação
    movimentacao = Movimentacao(
        tipo="lote_excluido",
        entidade_tipo="lote",
        entidade_id=lote_id,
        descricao=f"Lote {numero_lote} excluído",
        usuario_id=usuario_atual.id,
        dados_anteriores={"numero": numero_lote}
    )
    db.add(movimentacao)
    
    # Excluir lote
    db.delete(lote)
    
    db.commit()
    
    return RedirectResponse(url="/lotes/", status_code=302)

@router.get("/{lote_id}/etiqueta")
async def gerar_etiqueta_lote(lote_id: int, db: Session = Depends(get_db)):
    """Gera e retorna PDF da etiqueta do lote"""
    lote = db.query(Lote).filter(Lote.id == lote_id).first()
    if not lote:
        raise HTTPException(status_code=404, detail="Lote não encontrado")
    
    # Carregar relacionamentos
    caixa = None
    if lote.caixa_id:
        caixa = db.query(Caixa).filter(Caixa.id == lote.caixa_id).first()
    
    usuario = None
    if lote.usuario_criador_id:
        usuario = db.query(Usuario).filter(Usuario.id == lote.usuario_criador_id).first()
    
    # Obter dados do lote
    numero_lote = lote.numero
    numero_caixa = caixa.numero if caixa else None
    data_criacao = lote.data_criacao
    usuario_nome = usuario.nome if usuario else None
    usuario_email = usuario.email if usuario else None
    descricao = lote.descricao if lote.descricao else None
    
    # Gerar PDF da etiqueta
    pdf_buffer = gerar_etiqueta_lote_pdf(
        numero_lote=numero_lote,
        numero_caixa=numero_caixa,
        data_criacao=data_criacao,
        usuario_nome=usuario_nome,
        usuario_email=usuario_email,
        descricao=descricao
    )
    
    # Nome do arquivo
    nome_arquivo = f"etiqueta_lote_{lote_id}_{numero_lote.replace(' ', '_')}.pdf"
    
    # Retornar PDF como download
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{nome_arquivo}"'
        }
    )

@router.get("/{lote_id}", response_class=HTMLResponse)
async def detalhes_lote(lote_id: int, request: Request, db: Session = Depends(get_db)):
    """Detalhes de um lote"""
    from app.models import Movimentacao
    from sqlalchemy import desc
    
    lote = db.query(Lote).filter(Lote.id == lote_id).first()
    if not lote:
        raise HTTPException(status_code=404, detail="Lote não encontrado")
    
    protocolos = db.query(Protocolo).filter(Protocolo.lote_id == lote_id).all()
    
    # Buscar movimentações do lote
    movimentacoes = db.query(Movimentacao).filter(
        Movimentacao.entidade_tipo == "lote",
        Movimentacao.entidade_id == lote_id
    ).order_by(desc(Movimentacao.data_movimentacao)).all()
    
    context = {
        "request": request,
        "lote": lote,
        "protocolos": protocolos,
        "movimentacoes": movimentacoes
    }
    
    return templates.TemplateResponse("lotes/detalhes.html", context)
