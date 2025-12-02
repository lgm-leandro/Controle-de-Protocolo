"""
Rotas para gestão de cobranças particulares
"""
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc
from datetime import datetime
from typing import Optional
from decimal import Decimal

from app.database import get_db
from app.models import CobrancaParticular, CobrancaHistorico, Movimentacao, Usuario
from app.auth import get_current_user_from_cookie
from app.templates_config import templates

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def listar_cobrancas(
    request: Request,
    status_filter: str = "",
    convenio_filter: str = "",
    busca: str = "",
    db: Session = Depends(get_db)
):
    """Lista todas as cobranças particulares"""
    query = db.query(CobrancaParticular)
    
    # Filtros
    if status_filter:
        query = query.filter(CobrancaParticular.status == status_filter)
    
    if convenio_filter:
        query = query.filter(CobrancaParticular.convenio.ilike(f"%{convenio_filter}%"))
    
    if busca:
        busca_filtros = [
            CobrancaParticular.atendimento.ilike(f"%{busca}%"),
            CobrancaParticular.motivo.ilike(f"%{busca}%"),
            CobrancaParticular.descricao.ilike(f"%{busca}%")
        ]
        
        # Adicionar filtro de unidade se o campo existir
        try:
            busca_filtros.insert(0, CobrancaParticular.unidade.ilike(f"%{busca}%"))
        except (AttributeError, Exception):
            pass
        
        query = query.filter(or_(*busca_filtros))
    
    try:
        cobrancas = query.order_by(CobrancaParticular.data.desc(), CobrancaParticular.data_criacao.desc()).all()
    except Exception as e:
        try:
            cobrancas = query.all()
        except:
            cobrancas = []
    
    # Estatísticas
    try:
        total_pendentes = db.query(CobrancaParticular).filter(CobrancaParticular.status == "pendente").count()
        total_resolvidas = db.query(CobrancaParticular).filter(CobrancaParticular.status == "resolvida").count()
        total_em_andamento = db.query(CobrancaParticular).filter(CobrancaParticular.status == "em_andamento").count()
    except:
        total_pendentes = 0
        total_resolvidas = 0
        total_em_andamento = 0
    
    # Lista de convênios únicos para filtro
    try:
        convenios = db.query(CobrancaParticular.convenio).distinct().all()
        convenios_list = sorted([c[0] for c in convenios if c[0]])
    except:
        convenios_list = []
    
    context = {
        "request": request,
        "cobrancas": cobrancas,
        "status_filter": status_filter,
        "convenio_filter": convenio_filter,
        "busca": busca,
        "total_pendentes": total_pendentes,
        "total_resolvidas": total_resolvidas,
        "total_em_andamento": total_em_andamento,
        "convenios": convenios_list
    }
    
    return templates.TemplateResponse("cobrancas/listar.html", context)


@router.get("/criar", response_class=HTMLResponse)
async def criar_cobranca_page(request: Request, db: Session = Depends(get_db)):
    """Página de criação de cobrança"""
    try:
        # Lista de convênios existentes para sugestões
        convenios = db.query(CobrancaParticular.convenio).distinct().all()
        convenios_list = sorted([c[0] for c in convenios if c[0]])
        
        # Lista de motivos únicos
        motivos = db.query(CobrancaParticular.motivo).distinct().all()
        motivos_list = sorted([m[0] for m in motivos if m[0]])
        
        # Lista de unidades únicas - tratamento para caso a coluna não exista
        try:
            unidades = db.query(CobrancaParticular.unidade).distinct().all()
            unidades_list = sorted([u[0] for u in unidades if u[0]])
        except Exception as e:
            # Se a coluna unidade não existir ainda, usar lista vazia
            unidades_list = []
    except Exception as e:
        import traceback
        print(f"Erro ao buscar dados para formulário: {traceback.format_exc()}")
        convenios_list = []
        motivos_list = []
        unidades_list = []
    
    context = {
        "request": request,
        "convenios": convenios_list,
        "motivos": motivos_list,
        "unidades": unidades_list
    }
    
    return templates.TemplateResponse("cobrancas/criar.html", context)


@router.post("/criar")
async def criar_cobranca(
    request: Request,
    data: str = Form(...),
    unidade: Optional[str] = Form(None),
    atendimento: str = Form(...),
    convenio: str = Form(...),
    motivo: str = Form(...),
    descricao: Optional[str] = Form(None),
    valor: Optional[str] = Form(None),
    status: str = Form("pendente"),
    db: Session = Depends(get_db)
):
    """Cria nova cobrança particular"""
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        raise HTTPException(status_code=401, detail="Usuário não autenticado")
    
    # Converter data
    try:
        data_obj = datetime.strptime(data, "%Y-%m-%d")
    except ValueError:
        try:
            data_obj = datetime.strptime(data, "%d/%m/%Y")
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de data inválido. Use DD/MM/AAAA ou AAAA-MM-DD")
    
    # Converter valor
    valor_decimal = None
    if valor:
        try:
            valor_clean = valor.replace("R$", "").replace(" ", "").replace(",", ".")
            valor_decimal = Decimal(valor_clean)
        except:
            raise HTTPException(status_code=400, detail="Valor inválido")
    
    # Criar cobrança
    cobranca = CobrancaParticular(
        data=data_obj,
        unidade=unidade.strip() if unidade else None,
        atendimento=atendimento.strip(),
        convenio=convenio.strip(),
        motivo=motivo.strip(),
        descricao=descricao.strip() if descricao else None,
        valor=valor_decimal,
        status=status,
        observacoes=None,
        usuario_criador_id=usuario_atual.id
    )
    
    db.add(cobranca)
    db.flush()
    
    # Registrar movimentação
    mov = Movimentacao(
        tipo="cobranca_criada",
        entidade_tipo="cobranca",
        entidade_id=cobranca.id,
        descricao=f"Cobrança {atendimento} criada - {motivo}",
        usuario_id=usuario_atual.id,
        dados_novos={
            "atendimento": atendimento,
            "convenio": convenio,
            "motivo": motivo,
            "status": status
        }
    )
    db.add(mov)
    
    db.commit()
    
    return RedirectResponse(url="/cobrancas/", status_code=303)


@router.get("/{cobranca_id}", response_class=HTMLResponse)
async def detalhes_cobranca(
    request: Request,
    cobranca_id: int,
    db: Session = Depends(get_db)
):
    """Página de detalhes da cobrança"""
    cobranca = db.query(CobrancaParticular).filter(CobrancaParticular.id == cobranca_id).first()
    
    if not cobranca:
        raise HTTPException(status_code=404, detail="Cobrança não encontrada")
    
    # Buscar histórico de atendimentos ordenado por data (mais recente primeiro)
    historico = db.query(CobrancaHistorico).filter(
        CobrancaHistorico.cobranca_id == cobranca_id
    ).order_by(desc(CobrancaHistorico.data_criacao)).all()
    
    # Lista de usuários para atribuir responsável
    usuarios = db.query(Usuario).filter(Usuario.ativo == True).all()
    
    context = {
        "request": request,
        "cobranca": cobranca,
        "historico": historico,
        "usuarios": usuarios
    }
    
    return templates.TemplateResponse("cobrancas/detalhes.html", context)


@router.post("/{cobranca_id}/adicionar-historico")
async def adicionar_historico(
    request: Request,
    cobranca_id: int,
    anotacao: str = Form(...),
    db: Session = Depends(get_db)
):
    """Adiciona anotação ao histórico de atendimento"""
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        raise HTTPException(status_code=401, detail="Usuário não autenticado")
    
    cobranca = db.query(CobrancaParticular).filter(CobrancaParticular.id == cobranca_id).first()
    if not cobranca:
        raise HTTPException(status_code=404, detail="Cobrança não encontrada")
    
    # Criar histórico
    historico = CobrancaHistorico(
        cobranca_id=cobranca_id,
        anotacao=anotacao.strip(),
        usuario_id=usuario_atual.id
    )
    
    db.add(historico)
    cobranca.data_atualizacao = datetime.now()
    
    db.commit()
    
    return RedirectResponse(url=f"/cobrancas/{cobranca_id}", status_code=303)


@router.get("/{cobranca_id}/editar", response_class=HTMLResponse)
async def editar_cobranca_page(
    request: Request,
    cobranca_id: int,
    db: Session = Depends(get_db)
):
    """Página de edição de cobrança"""
    cobranca = db.query(CobrancaParticular).filter(CobrancaParticular.id == cobranca_id).first()
    
    if not cobranca:
        raise HTTPException(status_code=404, detail="Cobrança não encontrada")
    
    try:
        # Listas para sugestões
        convenios = db.query(CobrancaParticular.convenio).distinct().all()
        convenios_list = sorted([c[0] for c in convenios if c[0]])
        
        motivos = db.query(CobrancaParticular.motivo).distinct().all()
        motivos_list = sorted([m[0] for m in motivos if m[0]])
        
        unidades = db.query(CobrancaParticular.unidade).distinct().all()
        unidades_list = sorted([u[0] for u in unidades if u[0]])
    except:
        convenios_list = []
        motivos_list = []
        unidades_list = []
    
    usuarios = db.query(Usuario).filter(Usuario.ativo == True).all()
    
    context = {
        "request": request,
        "cobranca": cobranca,
        "convenios": convenios_list,
        "motivos": motivos_list,
        "unidades": unidades_list,
        "usuarios": usuarios
    }
    
    return templates.TemplateResponse("cobrancas/editar.html", context)


@router.post("/{cobranca_id}/editar")
async def editar_cobranca(
    request: Request,
    cobranca_id: int,
    data: str = Form(...),
    unidade: Optional[str] = Form(None),
    atendimento: str = Form(...),
    convenio: str = Form(...),
    motivo: str = Form(...),
    descricao: Optional[str] = Form(None),
    valor: Optional[str] = Form(None),
    status: str = Form(...),
    usuario_responsavel_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Atualiza cobrança"""
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        raise HTTPException(status_code=401, detail="Usuário não autenticado")
    
    cobranca = db.query(CobrancaParticular).filter(CobrancaParticular.id == cobranca_id).first()
    if not cobranca:
        raise HTTPException(status_code=404, detail="Cobrança não encontrada")
    
    # Guardar dados anteriores para rastreabilidade
    dados_anteriores = {
        "data": str(cobranca.data),
        "unidade": cobranca.unidade,
        "atendimento": cobranca.atendimento,
        "convenio": cobranca.convenio,
        "motivo": cobranca.motivo,
        "status": cobranca.status
    }
    
    # Converter data
    try:
        data_obj = datetime.strptime(data, "%Y-%m-%d")
    except ValueError:
        try:
            data_obj = datetime.strptime(data, "%d/%m/%Y")
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de data inválido")
    
    # Converter valor
    valor_decimal = None
    if valor:
        try:
            valor_clean = valor.replace("R$", "").replace(" ", "").replace(",", ".")
            valor_decimal = Decimal(valor_clean)
        except:
            raise HTTPException(status_code=400, detail="Valor inválido")
    
    # Atualizar campos
    cobranca.data = data_obj
    cobranca.unidade = unidade.strip() if unidade else None
    cobranca.atendimento = atendimento.strip()
    cobranca.convenio = convenio.strip()
    cobranca.motivo = motivo.strip()
    cobranca.descricao = descricao.strip() if descricao else None
    cobranca.valor = valor_decimal
    cobranca.observacoes = None
    
    # Atualizar status
    status_anterior = cobranca.status
    cobranca.status = status
    
    # Se mudou para resolvida, registrar data de resolução
    if status == "resolvida" and status_anterior != "resolvida":
        cobranca.data_resolucao = datetime.now()
    elif status != "resolvida":
        cobranca.data_resolucao = None
    
    # Atribuir responsável
    if usuario_responsavel_id and usuario_responsavel_id.strip():
        try:
            cobranca.usuario_responsavel_id = int(usuario_responsavel_id)
        except:
            cobranca.usuario_responsavel_id = None
    else:
        cobranca.usuario_responsavel_id = None
    
    cobranca.data_atualizacao = datetime.now()
    
    db.flush()
    
    # Registrar movimentação
    dados_novos = {
        "data": str(cobranca.data),
        "unidade": cobranca.unidade,
        "atendimento": cobranca.atendimento,
        "convenio": cobranca.convenio,
        "motivo": cobranca.motivo,
        "status": cobranca.status
    }
    
    mov = Movimentacao(
        tipo="cobranca_atualizada",
        entidade_tipo="cobranca",
        entidade_id=cobranca.id,
        descricao=f"Cobrança {atendimento} atualizada - Status: {status_anterior} → {status}",
        usuario_id=usuario_atual.id,
        dados_anteriores=dados_anteriores,
        dados_novos=dados_novos
    )
    db.add(mov)
    
    db.commit()
    
    return RedirectResponse(url=f"/cobrancas/{cobranca_id}", status_code=303)


@router.post("/{cobranca_id}/alterar-status")
async def alterar_status_cobranca(
    request: Request,
    cobranca_id: int,
    novo_status: str = Form(...),
    db: Session = Depends(get_db)
):
    """Altera status da cobrança rapidamente"""
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        raise HTTPException(status_code=401, detail="Usuário não autenticado")
    
    cobranca = db.query(CobrancaParticular).filter(CobrancaParticular.id == cobranca_id).first()
    if not cobranca:
        raise HTTPException(status_code=404, detail="Cobrança não encontrada")
    
    status_anterior = cobranca.status
    cobranca.status = novo_status
    
    # Se mudou para resolvida, registrar data de resolução
    if novo_status == "resolvida" and status_anterior != "resolvida":
        cobranca.data_resolucao = datetime.now()
    elif novo_status != "resolvida":
        cobranca.data_resolucao = None
    
    cobranca.data_atualizacao = datetime.now()
    
    # Registrar movimentação
    mov = Movimentacao(
        tipo="cobranca_status_alterado",
        entidade_tipo="cobranca",
        entidade_id=cobranca.id,
        descricao=f"Status alterado: {status_anterior} → {novo_status}",
        usuario_id=usuario_atual.id,
        dados_anteriores={"status": status_anterior},
        dados_novos={"status": novo_status}
    )
    db.add(mov)
    
    db.commit()
    
    return RedirectResponse(url=f"/cobrancas/{cobranca_id}", status_code=303)

