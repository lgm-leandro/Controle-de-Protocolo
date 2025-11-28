"""
Script auxiliar para aplicar migrações do Alembic
Uso: python scripts/migrate.py
"""
import sys
from pathlib import Path

# Adicionar o diretório raiz ao path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from alembic import command
from alembic.config import Config

if __name__ == "__main__":
    alembic_cfg = Config("alembic.ini")
    
    print("🔄 Aplicando migrações do Alembic...")
    try:
        command.upgrade(alembic_cfg, "head")
        print("✅ Migrações aplicadas com sucesso!")
    except Exception as e:
        print(f"❌ Erro ao aplicar migrações: {e}")
        sys.exit(1)

