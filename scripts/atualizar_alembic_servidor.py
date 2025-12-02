"""
Script para atualizar a versão do Alembic no servidor quando as tabelas já existem.
Use este script quando o banco de dados já contém todas as tabelas, mas o Alembic
está em uma versão antiga.

Execute: python scripts/atualizar_alembic_servidor.py
"""
from alembic.config import Config
from alembic import command
from alembic.script import ScriptDirectory
from app.database import engine
from sqlalchemy import text

def atualizar_versao_alembic():
    """Atualiza a versão do Alembic para a mais recente sem executar migrações"""
    
    alembic_cfg = Config("alembic.ini")
    script = ScriptDirectory.from_config(alembic_cfg)
    
    # Obter a versão mais recente (head)
    heads = script.get_revision("head")
    head_revision = heads.revision if hasattr(heads, 'revision') else str(heads)
    
    print(f"📌 Versão mais recente do Alembic: {head_revision}")
    
    # Verificar versão atual no banco
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version_num FROM alembic_version"))
        row = result.fetchone()
        current_version = row[0] if row else None
        
        if current_version:
            print(f"📌 Versão atual no banco: {current_version}")
        else:
            print("⚠️  Nenhuma versão encontrada no banco!")
        
        if current_version == head_revision:
            print("✅ O banco já está na versão mais recente!")
            return
        
        # Atualizar para a versão mais recente
        print(f"\n🔄 Atualizando versão do Alembic para {head_revision}...")
        conn.execute(text(f"UPDATE alembic_version SET version_num = '{head_revision}'"))
        conn.commit()
        
        print(f"✅ Versão atualizada com sucesso para {head_revision}!")
        print("\n⚠️  IMPORTANTE: Certifique-se de que todas as tabelas já existem no banco!")
        print("   Se alguma tabela estiver faltando, execute 'alembic upgrade head' manualmente.")

if __name__ == "__main__":
    try:
        atualizar_versao_alembic()
    except Exception as e:
        print(f"❌ Erro ao atualizar versão: {e}")
        import traceback
        traceback.print_exc()

