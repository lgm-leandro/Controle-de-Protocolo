"""
Configurações da aplicação
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Nome da aplicação
    APP_NAME: str = "Sistema de Gestão de Faturamento"
    APP_VERSION: str = "1.0.0"
    
    # Segurança
    SECRET_KEY: str = os.getenv("SECRET_KEY", "sua-chave-secreta-mude-isso-em-producao")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30 * 24 * 60  # 30 dias
    
    # Banco de Dados
    DATABASE_URL: str = "sqlite:///./instance/database.db"
    
    # Diretórios
    BASE_DIR: Path = Path(__file__).parent
    INSTANCE_DIR: Path = BASE_DIR / "instance"
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    STATIC_DIR: Path = BASE_DIR / "app" / "static"
    TEMPLATES_DIR: Path = BASE_DIR / "app" / "templates"
    
    # Uploads
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {".pdf", ".png", ".jpg", ".jpeg"}
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Criar diretórios se não existirem
settings = Settings()
settings.INSTANCE_DIR.mkdir(exist_ok=True)
settings.UPLOAD_DIR.mkdir(exist_ok=True)
(settings.UPLOAD_DIR / "etiquetas").mkdir(exist_ok=True)
(settings.UPLOAD_DIR / "relatorios").mkdir(exist_ok=True)

