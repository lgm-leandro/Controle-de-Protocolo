"""
Rotas de autenticação
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from app.database import get_db
from app.models import Usuario
from app.auth import (
    verify_password, 
    get_password_hash, 
    create_access_token,
    get_current_user,
    security
)
from app.templates_config import templates
from config import settings

router = APIRouter()

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Página de login"""
    return templates.TemplateResponse("auth/login.html", {"request": request})

@router.post("/login")
async def login(
    request: Request,
    login: str = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db)
):
    """Autentica usuário"""
    try:
        user = db.query(Usuario).filter(Usuario.login == login).first()
        
        if not user or not verify_password(senha, user.senha_hash):
            error = "Login ou senha incorretos"
            return templates.TemplateResponse(
                "auth/login.html",
                {"request": request, "error": error},
                status_code=status.HTTP_401_UNAUTHORIZED
            )
        
        if not user.ativo:
            error = "Usuário inativo"
            return templates.TemplateResponse(
                "auth/login.html",
                {"request": request, "error": error},
                status_code=status.HTTP_403_FORBIDDEN
            )
        
        # Criar token
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": str(user.id)},
            expires_delta=access_token_expires
        )
        
        # Redirecionar para dashboard
        response = RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)
        response.set_cookie(key="access_token", value=access_token, httponly=True, max_age=2592000)
        return response
        
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"❌ ERRO ao fazer login: {error_detail}")
        
        # Retornar página de login com erro
        error = f"Erro ao fazer login: {str(e)}"
        return templates.TemplateResponse(
            "auth/login.html",
            {"request": request, "error": error},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@router.get("/logout")
async def logout():
    """Faz logout"""
    response = RedirectResponse(url="/auth/login", status_code=status.HTTP_302_FOUND)
    response.delete_cookie(key="access_token")
    return response

@router.get("/me")
async def get_current_user_info(current_user: Usuario = Depends(get_current_user)):
    """Retorna informações do usuário atual"""
    return {
        "id": current_user.id,
        "nome": current_user.nome,
        "login": current_user.login,
        "email": current_user.email
    }

