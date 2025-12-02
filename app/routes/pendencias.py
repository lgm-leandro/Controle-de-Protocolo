"""
Rotas para gestão de pendências
"""
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import datetime
from typing import Optional
from decimal import Decimal

from app.database import get_db
from app.models import Pendencia, Movimentacao, Usuario
from app.auth import get_current_user_from_cookie
from app.templates_config import templates

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def listar_pendencias(
    request: Request,
    status_filter: str = "",
    convenio_filter: str = "",
    busca: str = "",
    db: Session = Depends(get_db)
):
    """Lista todas as pendências"""
    query = db.query(Pendencia)
    
    # Filtros
    if status_filter:
        query = query.filter(Pendencia.status == status_filter)
    
    if convenio_filter:
        query = query.filter(Pendencia.convenio.ilike(f"%{convenio_filter}%"))
    
    if busca:
        # Verificar se o campo unidade existe antes de usar
        busca_filtros = [
            Pendencia.atendimento.ilike(f"%{busca}%"),
            Pendencia.recepcao.ilike(f"%{busca}%"),
            Pendencia.motivo.ilike(f"%{busca}%"),
            Pendencia.descricao.ilike(f"%{busca}%")
        ]
        
        # Adicionar filtro de unidade apenas se o campo existir (tenta usar, se falhar ignora)
        try:
            # Testar se o campo existe tentando criar o filtro
            busca_filtros.insert(0, Pendencia.unidade.ilike(f"%{busca}%"))
        except (AttributeError, Exception):
            pass  # Campo unidade não existe ainda
        
        query = query.filter(or_(*busca_filtros))
    
    try:
        pendencias = query.order_by(Pendencia.data.desc(), Pendencia.data_criacao.desc()).all()
    except Exception as e:
        # Se houver erro na query (campo não existe), tentar sem ordenação por data
        try:
            pendencias = query.all()
        except:
            pendencias = []
    
    # Estatísticas
    try:
        total_pendentes = db.query(Pendencia).filter(Pendencia.status == "pendente").count()
        total_resolvidas = db.query(Pendencia).filter(Pendencia.status == "resolvida").count()
        total_em_andamento = db.query(Pendencia).filter(Pendencia.status == "em_andamento").count()
    except:
        total_pendentes = 0
        total_resolvidas = 0
        total_em_andamento = 0
    
    # Lista de convênios únicos para filtro
    try:
        convenios = db.query(Pendencia.convenio).distinct().all()
        convenios_list = sorted([c[0] for c in convenios if c[0]])
    except:
        convenios_list = []
    
    context = {
        "request": request,
        "pendencias": pendencias,
        "status_filter": status_filter,
        "convenio_filter": convenio_filter,
        "busca": busca,
        "total_pendentes": total_pendentes,
        "total_resolvidas": total_resolvidas,
        "total_em_andamento": total_em_andamento,
        "convenios": convenios_list
    }
    
    return templates.TemplateResponse("pendencias/listar.html", context)


@router.get("/criar", response_class=HTMLResponse)
async def criar_pendencia_page(request: Request, db: Session = Depends(get_db)):
    """Página de criação de pendência"""
    # Lista de convênios existentes para sugestões
    convenios = db.query(Pendencia.convenio).distinct().all()
    convenios_list = sorted([c[0] for c in convenios if c[0]])
    
    # Lista de recepcionistas únicos
    recepcionistas = db.query(Pendencia.recepcao).distinct().all()
    recepcionistas_list = sorted([r[0] for r in recepcionistas if r[0]])
    
    # Lista de motivos únicos
    motivos = db.query(Pendencia.motivo).distinct().all()
    motivos_list = sorted([m[0] for m in motivos if m[0]])
    
    # Lista de unidades únicas
    try:
        unidades = db.query(Pendencia.unidade).distinct().all()
        unidades_list = sorted([u[0] for u in unidades if u[0]])
    except:
        unidades_list = []
    
    context = {
        "request": request,
        "convenios": convenios_list,
        "recepcionistas": recepcionistas_list,
        "motivos": motivos_list,
        "unidades": unidades_list
    }
    
    return templates.TemplateResponse("pendencias/criar.html", context)


@router.post("/criar")
async def criar_pendencia(
    request: Request,
    data: str = Form(...),
    unidade: Optional[str] = Form(None),
    atendimento: str = Form(...),
    convenio: str = Form(...),
    recepcao: str = Form(...),
    motivo: str = Form(...),
    descricao: Optional[str] = Form(None),
    valor: Optional[str] = Form(None),
    status: str = Form("pendente"),
    observacoes: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Cria nova pendência"""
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
            # Remover R$ e espaços, trocar vírgula por ponto
            valor_clean = valor.replace("R$", "").replace(" ", "").replace(",", ".")
            valor_decimal = Decimal(valor_clean)
        except:
            raise HTTPException(status_code=400, detail="Valor inválido")
    
    # Criar pendência
    pendencia = Pendencia(
        data=data_obj,
        unidade=unidade.strip() if unidade else None,
        atendimento=atendimento.strip(),
        convenio=convenio.strip(),
        recepcao=recepcao.strip(),
        motivo=motivo.strip(),
        descricao=descricao.strip() if descricao else None,
        valor=valor_decimal,
        status=status,
        observacoes=observacoes.strip() if observacoes else None,
        usuario_criador_id=usuario_atual.id
    )
    
    db.add(pendencia)
    db.flush()
    
    # Registrar movimentação
    mov = Movimentacao(
        tipo="pendencia_criada",
        entidade_tipo="pendencia",
        entidade_id=pendencia.id,
        descricao=f"Pendência {atendimento} criada - {motivo}",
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
    
    return RedirectResponse(url="/pendencias/", status_code=303)


@router.get("/{pendencia_id}", response_class=HTMLResponse)
async def detalhes_pendencia(
    request: Request,
    pendencia_id: int,
    db: Session = Depends(get_db)
):
    """Página de detalhes da pendência"""
    pendencia = db.query(Pendencia).filter(Pendencia.id == pendencia_id).first()
    
    if not pendencia:
        raise HTTPException(status_code=404, detail="Pendência não encontrada")
    
    # Buscar histórico de movimentações
    movimentacoes = db.query(Movimentacao).filter(
        Movimentacao.entidade_tipo == "pendencia",
        Movimentacao.entidade_id == pendencia_id
    ).order_by(Movimentacao.data_movimentacao.desc()).all()
    
    # Lista de usuários para atribuir responsável
    usuarios = db.query(Usuario).filter(Usuario.ativo == True).all()
    
    context = {
        "request": request,
        "pendencia": pendencia,
        "movimentacoes": movimentacoes,
        "usuarios": usuarios
    }
    
    return templates.TemplateResponse("pendencias/detalhes.html", context)


@router.get("/{pendencia_id}/editar", response_class=HTMLResponse)
async def editar_pendencia_page(
    request: Request,
    pendencia_id: int,
    db: Session = Depends(get_db)
):
    """Página de edição de pendência"""
    pendencia = db.query(Pendencia).filter(Pendencia.id == pendencia_id).first()
    
    if not pendencia:
        raise HTTPException(status_code=404, detail="Pendência não encontrada")
    
    # Listas para sugestões
    convenios = db.query(Pendencia.convenio).distinct().all()
    convenios_list = sorted([c[0] for c in convenios if c[0]])
    
    recepcionistas = db.query(Pendencia.recepcao).distinct().all()
    recepcionistas_list = sorted([r[0] for r in recepcionistas if r[0]])
    
    motivos = db.query(Pendencia.motivo).distinct().all()
    motivos_list = sorted([m[0] for m in motivos if m[0]])
    
    # Lista de unidades únicas
    try:
        unidades = db.query(Pendencia.unidade).distinct().all()
        unidades_list = sorted([u[0] for u in unidades if u[0]])
    except:
        unidades_list = []
    
    usuarios = db.query(Usuario).filter(Usuario.ativo == True).all()
    
    context = {
        "request": request,
        "pendencia": pendencia,
        "convenios": convenios_list,
        "recepcionistas": recepcionistas_list,
        "motivos": motivos_list,
        "unidades": unidades_list,
        "usuarios": usuarios
    }
    
    return templates.TemplateResponse("pendencias/editar.html", context)


@router.post("/{pendencia_id}/editar")
async def editar_pendencia(
    request: Request,
    pendencia_id: int,
    data: str = Form(...),
    unidade: Optional[str] = Form(None),
    atendimento: str = Form(...),
    convenio: str = Form(...),
    recepcao: str = Form(...),
    motivo: str = Form(...),
    descricao: Optional[str] = Form(None),
    valor: Optional[str] = Form(None),
    status: str = Form(...),
    observacoes: Optional[str] = Form(None),
    usuario_responsavel_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Atualiza pendência"""
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        raise HTTPException(status_code=401, detail="Usuário não autenticado")
    
    pendencia = db.query(Pendencia).filter(Pendencia.id == pendencia_id).first()
    if not pendencia:
        raise HTTPException(status_code=404, detail="Pendência não encontrada")
    
    # Guardar dados anteriores para rastreabilidade
    dados_anteriores = {
        "data": str(pendencia.data),
        "unidade": pendencia.unidade,
        "atendimento": pendencia.atendimento,
        "convenio": pendencia.convenio,
        "recepcao": pendencia.recepcao,
        "motivo": pendencia.motivo,
        "descricao": pendencia.descricao,
        "valor": str(pendencia.valor) if pendencia.valor else None,
        "status": pendencia.status,
        "usuario_responsavel_id": pendencia.usuario_responsavel_id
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
    pendencia.data = data_obj
    pendencia.unidade = unidade.strip() if unidade else None
    pendencia.atendimento = atendimento.strip()
    pendencia.convenio = convenio.strip()
    pendencia.recepcao = recepcao.strip()
    pendencia.motivo = motivo.strip()
    pendencia.descricao = descricao.strip() if descricao else None
    pendencia.valor = valor_decimal
    pendencia.observacoes = observacoes.strip() if observacoes else None
    
    # Atualizar status
    status_anterior = pendencia.status
    pendencia.status = status
    
    # Se mudou para resolvida, registrar data de resolução
    if status == "resolvida" and status_anterior != "resolvida":
        pendencia.data_resolucao = datetime.now()
    elif status != "resolvida":
        pendencia.data_resolucao = None
    
    # Atribuir responsável
    if usuario_responsavel_id and usuario_responsavel_id.strip():
        try:
            pendencia.usuario_responsavel_id = int(usuario_responsavel_id)
        except:
            pendencia.usuario_responsavel_id = None
    else:
        pendencia.usuario_responsavel_id = None
    
    pendencia.data_atualizacao = datetime.now()
    
    db.flush()
    
    # Registrar movimentação
    dados_novos = {
        "data": str(pendencia.data),
        "unidade": pendencia.unidade,
        "atendimento": pendencia.atendimento,
        "convenio": pendencia.convenio,
        "recepcao": pendencia.recepcao,
        "motivo": pendencia.motivo,
        "status": pendencia.status,
        "usuario_responsavel_id": pendencia.usuario_responsavel_id
    }
    
    mov = Movimentacao(
        tipo="pendencia_atualizada",
        entidade_tipo="pendencia",
        entidade_id=pendencia.id,
        descricao=f"Pendência {atendimento} atualizada - Status: {status_anterior} → {status}",
        usuario_id=usuario_atual.id,
        dados_anteriores=dados_anteriores,
        dados_novos=dados_novos
    )
    db.add(mov)
    
    db.commit()
    
    return RedirectResponse(url=f"/pendencias/{pendencia_id}", status_code=303)


@router.post("/{pendencia_id}/alterar-status")
async def alterar_status_pendencia(
    request: Request,
    pendencia_id: int,
    novo_status: str = Form(...),
    db: Session = Depends(get_db)
):
    """Altera status da pendência rapidamente"""
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        raise HTTPException(status_code=401, detail="Usuário não autenticado")
    
    pendencia = db.query(Pendencia).filter(Pendencia.id == pendencia_id).first()
    if not pendencia:
        raise HTTPException(status_code=404, detail="Pendência não encontrada")
    
    status_anterior = pendencia.status
    pendencia.status = novo_status
    
    # Se mudou para resolvida, registrar data de resolução
    if novo_status == "resolvida" and status_anterior != "resolvida":
        pendencia.data_resolucao = datetime.now()
    elif novo_status != "resolvida":
        pendencia.data_resolucao = None
    
    pendencia.data_atualizacao = datetime.now()
    
    # Registrar movimentação
    mov = Movimentacao(
        tipo="pendencia_status_alterado",
        entidade_tipo="pendencia",
        entidade_id=pendencia.id,
        descricao=f"Status alterado: {status_anterior} → {novo_status}",
        usuario_id=usuario_atual.id,
        dados_anteriores={"status": status_anterior},
        dados_novos={"status": novo_status}
    )
    db.add(mov)
    
    db.commit()
    
    return RedirectResponse(url=f"/pendencias/{pendencia_id}", status_code=303)

