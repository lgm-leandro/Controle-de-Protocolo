"""
Rotas de gestão de usuários
"""
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models import Usuario
from app.auth import (
    get_password_hash,
    verify_password,
    get_current_user_from_cookie,
    get_menus_disponiveis
)
import json
from app.templates_config import templates

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def listar_usuarios(request: Request, db: Session = Depends(get_db)):
    """Lista todos os usuários"""
    usuarios = db.query(Usuario).order_by(Usuario.nome).all()
    
    context = {
        "request": request,
        "usuarios": usuarios
    }
    
    return templates.TemplateResponse("usuarios/listar.html", context)

@router.get("/criar", response_class=HTMLResponse)
async def criar_usuario_page(request: Request):
    """Página de criação de usuário"""
    context = {"request": request}
    return templates.TemplateResponse("usuarios/criar.html", context)

@router.post("/criar")
async def criar_usuario(
    request: Request,
    nome: str = Form(...),
    login: str = Form(...),
    email: str = Form(None),
    senha: str = Form(...),
    ativo: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Cria novo usuário"""
    try:
        # Converter ativo de string para bool (checkbox HTML envia "true" ou None)
        ativo_bool = ativo is not None and ativo.lower() in ("true", "1", "on")
        
        # Verificar se login já existe
        usuario_existente = db.query(Usuario).filter(Usuario.login == login).first()
        if usuario_existente:
            error = "Login já cadastrado"
            return templates.TemplateResponse(
                "usuarios/criar.html",
                {"request": request, "error": error, "nome": nome, "login": login, "email": email or ""},
                status_code=400
            )
        
        # Verificar email se fornecido
        if email and email.strip():
            usuario_email = db.query(Usuario).filter(Usuario.email == email).first()
            if usuario_email:
                error = "Email já cadastrado"
                return templates.TemplateResponse(
                    "usuarios/criar.html",
                    {"request": request, "error": error, "nome": nome, "login": login, "email": email},
                    status_code=400
                )
        
        # Criar usuário
        usuario = Usuario(
            nome=nome,
            login=login,
            email=email.strip() if email and email.strip() else None,
            senha_hash=get_password_hash(senha),
            ativo=ativo_bool
        )
        
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
        
        return RedirectResponse(url="/usuarios/", status_code=302)
    
    except Exception as e:
        db.rollback()
        import traceback
        error_detail = traceback.format_exc()
        print(f"ERRO ao criar usuário: {error_detail}")
        error = f"Erro ao criar usuário: {str(e)}"
        return templates.TemplateResponse(
            "usuarios/criar.html",
            {"request": request, "error": error, "nome": nome or "", "login": login or "", "email": email or ""},
            status_code=500
        )

@router.get("/{usuario_id}/editar", response_class=HTMLResponse)
async def editar_usuario_page(usuario_id: int, request: Request, db: Session = Depends(get_db)):
    """Página de edição de usuário"""
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    menus_disponiveis = get_menus_disponiveis()
    
    # Usar método auxiliar para garantir permissões válidas
    permissoes = usuario.get_permissoes_dict()
    
    context = {
        "request": request,
        "usuario": usuario,
        "menus_disponiveis": menus_disponiveis,
        "permissoes": permissoes
    }
    
    return templates.TemplateResponse("usuarios/editar.html", context)

@router.post("/{usuario_id}/editar")
async def editar_usuario(
    usuario_id: int,
    request: Request,
    nome: str = Form(...),
    login: str = Form(...),
    email: str = Form(None),
    senha: Optional[str] = Form(None),
    ativo: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Edita usuário"""
    try:
        usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")
        
        # Converter ativo de string para bool (checkbox HTML envia "true" ou None)
        ativo_bool = ativo is not None and ativo.lower() in ("true", "1", "on")
        
        # Verificar se login já existe em outro usuário
        usuario_login = db.query(Usuario).filter(
            Usuario.login == login,
            Usuario.id != usuario_id
        ).first()
        if usuario_login:
            # Recarregar dados para o template
            menus_disponiveis = get_menus_disponiveis()
            permissoes = usuario.get_permissoes_dict()
            
            error = "Login já cadastrado para outro usuário"
            return templates.TemplateResponse(
                "usuarios/editar.html",
                {
                    "request": request, 
                    "usuario": usuario, 
                    "error": error,
                    "menus_disponiveis": menus_disponiveis,
                    "permissoes": permissoes
                },
                status_code=400
            )
        
        # Verificar email se fornecido
        if email and email.strip():
            usuario_email = db.query(Usuario).filter(
                Usuario.email == email,
                Usuario.id != usuario_id
            ).first()
            if usuario_email:
                # Recarregar dados para o template
                menus_disponiveis = get_menus_disponiveis()
                permissoes = {}
                try:
                    if usuario.permissoes is not None and isinstance(usuario.permissoes, dict):
                        permissoes = usuario.permissoes
                except:
                    permissoes = {}
                
                error = "Email já cadastrado para outro usuário"
                return templates.TemplateResponse(
                    "usuarios/editar.html",
                    {
                        "request": request, 
                        "usuario": usuario, 
                        "error": error,
                        "menus_disponiveis": menus_disponiveis,
                        "permissoes": permissoes
                    },
                    status_code=400
                )
        
        # Atualizar dados
        usuario.nome = nome
        usuario.login = login
        
        # Atualizar email: se fornecido, atualiza; se vazio, define como None
        if email and email.strip():
            usuario.email = email.strip()
        else:
            # Se campo vazio, definir como None (o banco deve permitir após migração)
            usuario.email = None
        
        usuario.ativo = ativo_bool
        
        # Atualizar senha se fornecida
        if senha and senha.strip():
            usuario.senha_hash = get_password_hash(senha)
        
        # Processar permissões do formulário
        try:
            menus_disponiveis = get_menus_disponiveis()
            permissoes = {}
            
            # Ler dados do formulário
            form_data = dict(await request.form())
            
            # Processar cada menu disponível
            for menu_key in menus_disponiveis.keys():
                # Verificar se o menu principal está marcado
                if form_data.get(f"perm_{menu_key}") == "on":
                    permissoes[menu_key] = True
                    
                # Se tem subitens, processar cada um
                if menus_disponiveis[menu_key].get("subitems"):
                    sub_permissoes = {}
                    for sub_key in menus_disponiveis[menu_key]["subitems"].keys():
                        if form_data.get(f"perm_{menu_key}_{sub_key}") == "on":
                            sub_permissoes[sub_key] = True
                    if sub_permissoes:
                        permissoes[f"{menu_key}_items"] = sub_permissoes
                else:
                    permissoes[menu_key] = False
            
            # Verificar checkbox de acesso total (admin)
            acesso_total = form_data.get("acesso_total") == "on"
            
            # Se acesso total marcado ou nenhuma permissão específica, definir como None (admin)
            if acesso_total or not any(permissoes.values()):
                usuario.permissoes = None
            else:
                # Garantir que seja salvo como dicionário válido (SQLAlchemy JSON type faz a serialização)
                usuario.permissoes = permissoes
        except Exception as perm_error:
            # Se houver erro ao processar permissões, manter as permissões existentes
            print(f"⚠️ Erro ao processar permissões: {perm_error}")
            import traceback
            traceback.print_exc()
            # Não falhar a atualização por causa das permissões
        
        db.commit()
        db.refresh(usuario)
        
        return RedirectResponse(url="/usuarios/", status_code=302)
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        import traceback
        error_detail = traceback.format_exc()
        print(f"ERRO ao editar usuário: {error_detail}")
        
        # Tentar recarregar usuário para exibir na página de erro
        usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")
        
        # Recarregar dados para o template
        menus_disponiveis = get_menus_disponiveis()
        permissoes = usuario.get_permissoes_dict()
        
        error = f"Erro ao salvar alterações: {str(e)}"
        return templates.TemplateResponse(
            "usuarios/editar.html",
            {
                "request": request, 
                "usuario": usuario, 
                "error": error,
                "menus_disponiveis": menus_disponiveis,
                "permissoes": permissoes
            },
            status_code=500
        )

@router.post("/{usuario_id}/ativar")
async def ativar_usuario(usuario_id: int, db: Session = Depends(get_db)):
    """Ativa um usuário"""
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    usuario.ativo = True
    db.commit()
    
    return RedirectResponse(url="/usuarios/", status_code=302)

@router.post("/{usuario_id}/desativar")
async def desativar_usuario(usuario_id: int, db: Session = Depends(get_db)):
    """Desativa um usuário"""
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    usuario.ativo = False
    db.commit()
    
    return RedirectResponse(url="/usuarios/", status_code=302)

