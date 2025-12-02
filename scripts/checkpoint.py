"""
Script para criar checkpoint (backup completo) do sistema
"""
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
import sqlite3
import sys
import os

# Adicionar o diretório raiz ao path para importar config
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import settings


def criar_checkpoint(include_uploads: bool = False, include_code: bool = False):
    """
    Cria um checkpoint completo do sistema
    
    Args:
        include_uploads: Se True, inclui arquivos de uploads no backup
        include_code: Se True, inclui código fonte no backup (padrão: False)
    
    Returns:
        Path do arquivo de checkpoint criado
    """
    # Criar diretório de checkpoints se não existir
    checkpoints_dir = settings.BASE_DIR / "checkpoints"
    checkpoints_dir.mkdir(exist_ok=True)
    
    # Nome do arquivo com timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    checkpoint_filename = f"checkpoint_{timestamp}.zip"
    checkpoint_path = checkpoints_dir / checkpoint_filename
    
    print(f"📦 Criando checkpoint do sistema...")
    print(f"   Destino: {checkpoint_path}")
    
    # Criar arquivo ZIP
    with zipfile.ZipFile(checkpoint_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 1. Backup do banco de dados
        db_path = settings.INSTANCE_DIR / "database.db"
        if db_path.exists():
            print(f"   ✓ Fazendo backup do banco de dados...")
            # Fazer backup seguro do SQLite (backup online)
            backup_db_path = checkpoints_dir / f"database_backup_{timestamp}.db"
            
            try:
                # Backup online do SQLite (mais seguro)
                source = sqlite3.connect(str(db_path))
                backup = sqlite3.connect(str(backup_db_path))
                source.backup(backup)
                backup.close()
                source.close()
                
                # Adicionar ao ZIP
                zipf.write(backup_db_path, "database.db")
                
                # Remover arquivo temporário
                backup_db_path.unlink()
                
                print(f"   ✓ Banco de dados backup criado ({db_path.stat().st_size / 1024:.2f} KB)")
            except Exception as e:
                print(f"   ⚠ Erro ao fazer backup do banco: {e}")
                # Fallback: copiar arquivo diretamente
                zipf.write(db_path, "database.db")
        else:
            print(f"   ⚠ Banco de dados não encontrado em {db_path}")
        
        # 2. Arquivos de configuração importantes
        config_files = [
            "config.py",
            "requirements.txt",
            "alembic.ini",
        ]
        
        print(f"   ✓ Adicionando arquivos de configuração...")
        for config_file in config_files:
            config_path = settings.BASE_DIR / config_file
            if config_path.exists():
                zipf.write(config_path, config_file)
                print(f"      ✓ {config_file}")
        
        # 3. Migrações do Alembic
        alembic_dir = settings.BASE_DIR / "alembic"
        if alembic_dir.exists():
            print(f"   ✓ Adicionando migrações do Alembic...")
            for root, dirs, files in os.walk(alembic_dir):
                # Ignorar __pycache__
                dirs[:] = [d for d in dirs if d != '__pycache__']
                
                for file in files:
                    if file.endswith('.py'):
                        file_path = Path(root) / file
                        arcname = file_path.relative_to(settings.BASE_DIR)
                        zipf.write(file_path, str(arcname))
            print(f"      ✓ Migrações adicionadas")
        
        # 4. Uploads (opcional)
        if include_uploads:
            uploads_dir = settings.UPLOAD_DIR
            if uploads_dir.exists():
                print(f"   ✓ Adicionando arquivos de upload...")
                upload_count = 0
                for root, dirs, files in os.walk(uploads_dir):
                    for file in files:
                        file_path = Path(root) / file
                        arcname = file_path.relative_to(settings.BASE_DIR)
                        zipf.write(file_path, str(arcname))
                        upload_count += 1
                print(f"      ✓ {upload_count} arquivo(s) de upload adicionado(s)")
        
        # 5. Código fonte (opcional)
        if include_code:
            print(f"   ✓ Adicionando código fonte...")
            code_dirs = ["app"]
            code_extensions = ['.py', '.html', '.css', '.js', '.txt', '.md']
            
            for code_dir in code_dirs:
                code_path = settings.BASE_DIR / code_dir
                if code_path.exists():
                    for root, dirs, files in os.walk(code_path):
                        # Ignorar diretórios comuns
                        dirs[:] = [d for d in dirs if d not in ['__pycache__', '.git']]
                        
                        for file in files:
                            if any(file.endswith(ext) for ext in code_extensions):
                                file_path = Path(root) / file
                                arcname = file_path.relative_to(settings.BASE_DIR)
                                zipf.write(file_path, str(arcname))
            print(f"      ✓ Código fonte adicionado")
        
        # 6. Arquivo de informações do checkpoint
        info_content = f"""Checkpoint do Sistema de Gestão de Faturamento
=============================================

Data/Hora: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
Sistema: {settings.APP_NAME}
Versão: {settings.APP_VERSION}

Conteúdo do Backup:
- Banco de dados SQLite
- Arquivos de configuração
- Migrações do Alembic
"""
        if include_uploads:
            info_content += "- Arquivos de upload\n"
        if include_code:
            info_content += "- Código fonte\n"
        
        info_content += f"""
Tamanho do backup: {checkpoint_path.stat().st_size / (1024*1024):.2f} MB

Para restaurar:
1. Extraia este arquivo ZIP
2. Copie database.db para instance/database.db
3. Restaure os outros arquivos conforme necessário
"""
        
        zipf.writestr("CHECKPOINT_INFO.txt", info_content)
    
    file_size_mb = checkpoint_path.stat().st_size / (1024 * 1024)
    print(f"\n✅ Checkpoint criado com sucesso!")
    print(f"   Arquivo: {checkpoint_filename}")
    print(f"   Tamanho: {file_size_mb:.2f} MB")
    print(f"   Local: {checkpoint_path}")
    
    return checkpoint_path


def listar_checkpoints():
    """Lista todos os checkpoints disponíveis"""
    checkpoints_dir = settings.BASE_DIR / "checkpoints"
    
    if not checkpoints_dir.exists():
        print("Nenhum checkpoint encontrado.")
        return []
    
    checkpoints = sorted(
        checkpoints_dir.glob("checkpoint_*.zip"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )
    
    if not checkpoints:
        print("Nenhum checkpoint encontrado.")
        return []
    
    print(f"\n📋 Checkpoints disponíveis ({len(checkpoints)}):")
    print("-" * 80)
    
    for i, checkpoint in enumerate(checkpoints, 1):
        size_mb = checkpoint.stat().st_size / (1024 * 1024)
        mtime = datetime.fromtimestamp(checkpoint.stat().st_mtime)
        
        print(f"{i}. {checkpoint.name}")
        print(f"   Tamanho: {size_mb:.2f} MB")
        print(f"   Data: {mtime.strftime('%d/%m/%Y %H:%M:%S')}")
        print()
    
    return checkpoints


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Criar checkpoint (backup) do sistema")
    parser.add_argument(
        "--uploads",
        action="store_true",
        help="Incluir arquivos de upload no checkpoint"
    )
    parser.add_argument(
        "--code",
        action="store_true",
        help="Incluir código fonte no checkpoint"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="Listar checkpoints existentes"
    )
    
    args = parser.parse_args()
    
    if args.list:
        listar_checkpoints()
    else:
        checkpoint_path = criar_checkpoint(
            include_uploads=args.uploads,
            include_code=args.code
        )
        
        print(f"\n💡 Dica: Use 'python scripts/checkpoint.py --list' para ver todos os checkpoints")

