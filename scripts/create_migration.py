"""
Script auxiliar para criar migrações do Alembic
Uso: python scripts/create_migration.py "Descrição da migração"
"""
import sys
import os
from pathlib import Path

# Adicionar o diretório raiz ao path e mudar para ele
root_dir = Path(__file__).resolve().parents[1]
os.chdir(root_dir)
sys.path.insert(0, str(root_dir))

# Garantir que o Python encontra o pacote alembic instalado, não a pasta local
# Remover a pasta local do path temporariamente se necessário
if 'alembic' in sys.modules:
    del sys.modules['alembic']

# Importar depois de configurar o ambiente
from alembic import command
from alembic.config import Config

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("❌ Uso: python scripts/create_migration.py \"Descrição da migração\"")
        sys.exit(1)
    
    message = sys.argv[1]
    alembic_cfg = Config("alembic.ini")
    
    print(f"🔄 Criando migração: {message}")
    try:
        command.revision(alembic_cfg, autogenerate=True, message=message)
        print("✅ Migração criada com sucesso!")
        print("⚠️  IMPORTANTE: Revise o arquivo gerado em alembic/versions/ antes de commitar!")
    except Exception as e:
        print(f"❌ Erro ao criar migração: {e}")
        sys.exit(1)

