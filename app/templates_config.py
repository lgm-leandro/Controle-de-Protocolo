"""
Configuração de templates Jinja2
"""
from fastapi.templating import Jinja2Templates
from config import settings

templates = Jinja2Templates(directory=str(settings.TEMPLATES_DIR))

