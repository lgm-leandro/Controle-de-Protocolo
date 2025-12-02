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
    "/auth/login",  # GET e POST
    "/auth/logout",
    "/static/",
    "/health",  # Endpoint de verificação de saúde
]

def check_authentication(request: Request) -> bool:
    """Verifica se o usuário está autenticado"""
    try:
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
            try:
                db = next(get_db())
                try:
                    user = db.query(Usuario).filter(Usuario.id == int(user_id)).first()
                    if user and user.ativo:
                        return True
                finally:
                    db.close()
            except Exception as db_error:
                print(f"⚠️ Erro ao acessar banco de dados no middleware: {db_error}")
                return False
        except (JWTError, ValueError, TypeError) as jwt_error:
            # Token inválido ou expirado
            return False
        
        return False
    except Exception as e:
        # Qualquer outro erro, considerar não autenticado
        print(f"⚠️ Erro ao verificar autenticação: {e}")
        return False

class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware para exigir autenticação em todas as rotas"""
    
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        
        try:
            # Permitir rotas públicas (estáticos, login, logout)
            if any(path.startswith(route) for route in PUBLIC_ROUTES):
                response = await call_next(request)
                return response
            
            # Permitir rota raiz "/" - será tratada pela rota
            if path == "/":
                response = await call_next(request)
                return response
            
            # Para todas as outras rotas, verificar autenticação
            try:
                is_authenticated = check_authentication(request)
            except Exception as e:
                # Se houver erro ao verificar autenticação, permitir acesso à rota
                # mas deixar a rota tratar o erro
                print(f"⚠️ Erro ao verificar autenticação: {e}")
                is_authenticated = False
            
            if not is_authenticated:
                # Redirecionar para login
                return RedirectResponse(url="/auth/login", status_code=status.HTTP_302_FOUND)
            
            response = await call_next(request)
            return response
            
        except Exception as e:
            # Em caso de erro inesperado, tentar processar a requisição normalmente
            # Isso evita que o middleware bloqueie tudo
            import traceback
            print(f"❌ Erro no middleware de autenticação: {e}")
            print(traceback.format_exc())
            try:
                response = await call_next(request)
                return response
            except Exception as inner_error:
                # Se a requisição também falhar, retornar erro 500
                from fastapi.responses import JSONResponse
                return JSONResponse(
                    status_code=500,
                    content={"detail": f"Erro interno do servidor: {str(inner_error)}"}
                )

