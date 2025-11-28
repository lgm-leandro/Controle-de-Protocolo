"""
Aplicação principal FastAPI
"""
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import engine, get_db, Base
from app.auth import create_default_admin
from config import settings
import uvicorn

# Criar tabelas do banco de dados
Base.metadata.create_all(bind=engine)

# Inicializar FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Sistema de Gestão de Protocolos de Atendimento"
)

# Configurar arquivos estáticos e templates (ANTES do middleware)
app.mount("/static", StaticFiles(directory=str(settings.STATIC_DIR)), name="static")
from app.templates_config import templates

# Middleware de autenticação obrigatória
from app.middleware import AuthMiddleware
app.add_middleware(AuthMiddleware)

# Importar rotas
from app.routes import auth, protocolos, lotes, caixas, dashboard, relatorios, usuarios, rastreabilidade, importacao, admin

# Registrar rotas
app.include_router(auth.router, prefix="/auth", tags=["Autenticação"])
app.include_router(dashboard.router, tags=["Dashboard"])
app.include_router(protocolos.router, prefix="/protocolos", tags=["Protocolos"])
app.include_router(lotes.router, prefix="/lotes", tags=["Lotes"])
app.include_router(caixas.router, prefix="/caixas", tags=["Caixas"])
app.include_router(usuarios.router, prefix="/usuarios", tags=["Usuários"])
app.include_router(rastreabilidade.router, prefix="/rastreabilidade", tags=["Rastreabilidade"])
app.include_router(relatorios.router, prefix="/relatorios", tags=["Relatórios"])
app.include_router(importacao.router, prefix="/importacao", tags=["Importação"])
app.include_router(admin.router, prefix="/admin", tags=["Administração"])

@app.on_event("startup")
async def startup_event():
    """Executa migrações e cria usuário admin padrão ao iniciar"""
    # Executar migrações antigas (manter compatibilidade)
    try:
        from app.migrations import migrate_add_login_field, migrate_add_lote_data_fechamento, migrate_change_protocolo_data_atendimento_to_datetime, migrate_remove_unique_codigo_barras, migrate_make_email_nullable
        migrate_add_login_field()
        migrate_add_lote_data_fechamento()
        migrate_change_protocolo_data_atendimento_to_datetime()
        migrate_remove_unique_codigo_barras()
        migrate_make_email_nullable()  # Tornar email nullable
    except Exception as e:
        print(f"⚠️ Aviso na migração manual: {e}")
    
    # Aplicar migrações do Alembic automaticamente
    try:
        from alembic import command
        from alembic.config import Config
        from pathlib import Path
        
        alembic_ini = Path("alembic.ini")
        if alembic_ini.exists():
            alembic_cfg = Config(str(alembic_ini))
            # Tentar aplicar migrações - pode não haver migrações ainda
            try:
                command.upgrade(alembic_cfg, "head")
                print("✅ Migrações do Alembic aplicadas com sucesso!")
            except Exception as mig_error:
                # Se não houver migrações ainda, isso é normal
                error_msg = str(mig_error)
                if "Can't locate revision" not in error_msg:
                    print(f"ℹ️  Alembic: {error_msg}")
    except Exception as e:
        # Ignorar erros de configuração do Alembic silenciosamente
        pass
    
    db = next(get_db())
    try:
        create_default_admin(db)
        print("✅ Sistema iniciado com sucesso!")
        print(f"👤 Usuário admin padrão: admin")
        print(f"🔑 Senha padrão: admin123")
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Página inicial - redireciona para login"""
    from fastapi.responses import RedirectResponse
    from app.auth import get_current_user_from_cookie
    from app.database import get_db
    
    db = next(get_db())
    try:
        user = get_current_user_from_cookie(request, db)
        if user:
            return RedirectResponse(url="/dashboard", status_code=302)
        else:
            return RedirectResponse(url="/auth/login", status_code=302)
    finally:
        db.close()

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

