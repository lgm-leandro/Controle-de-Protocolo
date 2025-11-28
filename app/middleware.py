"""
Middleware para autenticação obrigatória
"""
from fastapi import Request, HTTPException, status
from fastapi.responses import RedirectResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from jose import JWTError, jwt
from app.database import get_db
from app.models import Usuario
from config import settings

# Rotas que NÃO precisam de autenticação
PUBLIC_ROUTES = [
    "/auth/login",
    "/auth/logout",
    "/static/",
]

def check_authentication(request: Request) -> bool:
    """Verifica se o usuário está autenticado"""
    # Verificar se a rota é pública
    path = request.url.path
    if any(path.startswith(route) for route in PUBLIC_ROUTES):
        return True
    
    # Verificar cookie de autenticação
    token = request.cookies.get("access_token")
    if not token:
        return False
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            return False
        
        # Verificar se usuário existe e está ativo
        db = next(get_db())
        try:
            user = db.query(Usuario).filter(Usuario.id == int(user_id)).first()
            if user and user.ativo:
                return True
        finally:
            db.close()
    except (JWTError, ValueError, TypeError):
        pass
    
    return False

class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware para exigir autenticação em todas as rotas"""
    
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        
        # Permitir rotas públicas (estáticos, login, logout)
        if any(path.startswith(route) for route in PUBLIC_ROUTES):
            response = await call_next(request)
            return response
        
        # Permitir rota raiz "/" - será tratada pela rota
        if path == "/":
            response = await call_next(request)
            return response
        
        # Para todas as outras rotas, verificar autenticação
        if not check_authentication(request):
            # Redirecionar para login
            return RedirectResponse(url="/auth/login", status_code=status.HTTP_302_FOUND)
        
        response = await call_next(request)
        return response

