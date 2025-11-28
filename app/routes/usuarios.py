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
    get_current_user_from_cookie
)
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
    ativo: bool = Form(True),
    db: Session = Depends(get_db)
):
    """Cria novo usuário"""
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
        ativo=ativo
    )
    
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    
    return RedirectResponse(url="/usuarios/", status_code=302)

@router.get("/{usuario_id}/editar", response_class=HTMLResponse)
async def editar_usuario_page(usuario_id: int, request: Request, db: Session = Depends(get_db)):
    """Página de edição de usuário"""
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    context = {
        "request": request,
        "usuario": usuario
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
    ativo: bool = Form(True),
    db: Session = Depends(get_db)
):
    """Edita usuário"""
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Verificar se login já existe em outro usuário
    usuario_login = db.query(Usuario).filter(
        Usuario.login == login,
        Usuario.id != usuario_id
    ).first()
    if usuario_login:
        error = "Login já cadastrado para outro usuário"
        return templates.TemplateResponse(
            "usuarios/editar.html",
            {"request": request, "usuario": usuario, "error": error},
            status_code=400
        )
    
    # Verificar email se fornecido
    if email and email.strip():
        usuario_email = db.query(Usuario).filter(
            Usuario.email == email,
            Usuario.id != usuario_id
        ).first()
        if usuario_email:
            error = "Email já cadastrado para outro usuário"
            return templates.TemplateResponse(
                "usuarios/editar.html",
                {"request": request, "usuario": usuario, "error": error},
                status_code=400
            )
    
    # Atualizar dados
    usuario.nome = nome
    usuario.login = login
    usuario.email = email.strip() if email and email.strip() else None
    usuario.ativo = ativo
    
    # Atualizar senha se fornecida
    if senha and senha.strip():
        usuario.senha_hash = get_password_hash(senha)
    
    db.commit()
    db.refresh(usuario)
    
    return RedirectResponse(url="/usuarios/", status_code=302)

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

