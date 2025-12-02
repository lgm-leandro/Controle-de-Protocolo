"""
Sistema de autenticação
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.database import get_db
from app.models import Usuario
from config import settings

# Configuração de hash de senhas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Security scheme
security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica se a senha está correta"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Gera hash da senha"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Cria token JWT"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Usuario:
    """Obtém o usuário atual autenticado"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        token = credentials.credentials
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(Usuario).filter(Usuario.id == user_id).first()
    if user is None:
        raise credentials_exception
    
    if not user.ativo:
        raise HTTPException(status_code=403, detail="Usuário inativo")
    
    return user

def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[Usuario]:
    """Obtém o usuário atual se estiver autenticado, caso contrário retorna None"""
    if credentials is None:
        return None
    try:
        return get_current_user(credentials, db)
    except:
        return None

def get_current_user_from_cookie(request: Request, db: Session = Depends(get_db)) -> Optional[Usuario]:
    """Obtém o usuário atual a partir do cookie de autenticação (retorna None se não autenticado)"""
    token = request.cookies.get("access_token")
    if not token:
        return None
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            return None
        
        user = db.query(Usuario).filter(Usuario.id == int(user_id)).first()
        if user and user.ativo:
            return user
    except (JWTError, ValueError, TypeError):
        pass
    
    return None

def get_current_user_required(request: Request, db: Session = Depends(get_db)) -> Usuario:
    """Obtém o usuário atual OBRIGANDO autenticação. Redireciona para login se não autenticado."""
    from fastapi.responses import RedirectResponse
    
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_302_FOUND, headers={"Location": "/auth/login"})
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_302_FOUND, headers={"Location": "/auth/login"})
        
        user = db.query(Usuario).filter(Usuario.id == int(user_id)).first()
        if not user or not user.ativo:
            raise HTTPException(status_code=status.HTTP_302_FOUND, headers={"Location": "/auth/login"})
        
        return user
    except (JWTError, ValueError, TypeError):
        raise HTTPException(status_code=status.HTTP_302_FOUND, headers={"Location": "/auth/login"})

# Função para criar usuário inicial (admin)
def create_default_admin(db: Session):
    """Cria usuário admin padrão se não existir"""
    admin = db.query(Usuario).filter(Usuario.login == "admin").first()
    if not admin:
        # Admin tem acesso a tudo (permissoes None = acesso total)
        admin = Usuario(
            nome="Administrador",
            login="admin",
            email=None,
            senha_hash=get_password_hash("admin123"),
            ativo=True,
            permissoes=None  # None = acesso total
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
    return admin

def usuario_tem_permissao(usuario: Usuario, permissao: str) -> bool:
    """Verifica se o usuário tem permissão para acessar um menu"""
    # Se não tem permissões definidas (None), tem acesso total (admin)
    if usuario.permissoes is None:
        return True
    
    # Se permissões está vazio, não tem acesso a nada
    if not usuario.permissoes:
        return False
    
    # Verifica se a permissão está na lista
    return usuario.permissoes.get(permissao, False)

def get_menus_disponiveis() -> dict:
    """Retorna lista de todos os menus disponíveis no sistema"""
    return {
        "protocolos": {
            "nome": "Protocolos",
            "subitems": {
                "dashboard": "Dashboard",
                "listar": "Listar Protocolos",
                "cadastro_rapido": "Cadastro Rápido",
                "pesquisar": "Pesquisar",
                "lotes": "Lotes",
                "caixas": "Caixas",
                "importar": "Importar Dados",
                "relatorios": "Relatórios"
            }
        },
        "pendencias": {
            "nome": "Pendências",
            "subitems": {}
        },
        "cobrancas": {
            "nome": "Cobranças Particulares",
            "subitems": {}
        },
        "usuarios": {
            "nome": "Usuários",
            "subitems": {}
        }
    }

