"""
Aplicação principal FastAPI
"""
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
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
    description="Sistema de Gestão de Faturamento"
)

# Configurar arquivos estáticos e templates (ANTES do middleware)
app.mount("/static", StaticFiles(directory=str(settings.STATIC_DIR)), name="static")
from app.templates_config import templates

# Handler de exceções global
from fastapi.exceptions import RequestValidationError, HTTPException as FastAPIHTTPException
from fastapi.responses import HTMLResponse, JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handler global para capturar todos os erros não tratados"""
    import traceback
    error_detail = traceback.format_exc()
    print(f"❌ ERRO NÃO TRATADO: {error_detail}")
    
    # Se for requisição HTML, retornar página de erro amigável
    if "text/html" in request.headers.get("accept", ""):
        error_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Erro - Sistema de Protocolos</title>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-5">
                <div class="row justify-content-center">
                    <div class="col-md-6">
                        <div class="alert alert-danger">
                            <h4 class="alert-heading">❌ Erro no Sistema</h4>
                            <p>Ocorreu um erro ao processar sua requisição.</p>
                            <hr>
                            <p class="mb-0">
                                <strong>Erro:</strong> {str(exc)}
                            </p>
                        </div>
                        <div class="text-center">
                            <a href="/auth/login" class="btn btn-primary">Voltar para Login</a>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        return HTMLResponse(content=error_html, status_code=500)
    
    # Se for API, retornar JSON
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "error_type": type(exc).__name__}
    )

@app.exception_handler(FastAPIHTTPException)
async def http_exception_handler(request: Request, exc: FastAPIHTTPException):
    """Handler para exceções HTTP do FastAPI"""
    if exc.status_code == 302:  # Redirect
        return RedirectResponse(url=exc.headers.get("Location", "/auth/login"), status_code=302)
    
    # Se for requisição HTML, retornar página de erro
    if "text/html" in request.headers.get("accept", ""):
        error_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Erro {exc.status_code}</title>
            <meta charset="utf-8">
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-5">
                <div class="alert alert-{'warning' if exc.status_code < 500 else 'danger'}">
                    <h4>Erro {exc.status_code}</h4>
                    <p>{exc.detail}</p>
                    <a href="/auth/login" class="btn btn-primary">Voltar para Login</a>
                </div>
            </div>
        </body>
        </html>
        """
        return HTMLResponse(content=error_html, status_code=exc.status_code)
    
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

# Middleware de autenticação obrigatória
from app.middleware import AuthMiddleware
app.add_middleware(AuthMiddleware)

# Importar rotas
from app.routes import auth, protocolos, lotes, caixas, dashboard, relatorios, usuarios, rastreabilidade, importacao, admin, pendencias, cobrancas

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
app.include_router(pendencias.router, prefix="/pendencias", tags=["Pendências"])
app.include_router(cobrancas.router, prefix="/cobrancas", tags=["Cobranças Particulares"])

@app.on_event("startup")
async def startup_event():
    """Executa migrações e cria usuário admin padrão ao iniciar"""
    print("\n" + "="*60)
    print("🚀 INICIANDO SISTEMA DE GESTÃO DE FATURAMENTO")
    print("="*60)
    
    # Executar migrações antigas (manter compatibilidade)
    print("\n📋 Verificando migrações antigas...")
    try:
        from app.migrations import migrate_add_login_field, migrate_add_lote_data_fechamento, migrate_change_protocolo_data_atendimento_to_datetime, migrate_remove_unique_codigo_barras, migrate_make_email_nullable, migrate_add_descricao_to_lote
        migrate_add_login_field()
        migrate_add_lote_data_fechamento()
        migrate_change_protocolo_data_atendimento_to_datetime()
        migrate_remove_unique_codigo_barras()
        migrate_make_email_nullable()  # Tornar email nullable
        migrate_add_descricao_to_lote()  # Adicionar campo descricao ao lote
    except Exception as e:
        print(f"⚠️ Aviso na migração manual: {e}")
    
    # Aplicar migrações do Alembic automaticamente
    print("📋 Aplicando migrações do Alembic...")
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
    
    # Criar usuário admin padrão (não bloquear startup se houver erro)
    print("👤 Verificando usuário admin...")
    try:
        db = next(get_db())
        try:
            create_default_admin(db)
            print("✅ Sistema iniciado com sucesso!")
            print(f"👤 Usuário admin padrão: admin")
            print(f"🔑 Senha padrão: admin123")
        finally:
            db.close()
    except Exception as e:
        print(f"⚠️ Aviso ao criar usuário admin: {e}")
        print("✅ Sistema iniciado (usuário admin pode já existir)")
    
    print("\n" + "="*60)
    print("✅ SERVIDOR PRONTO PARA ACEITAR REQUISIÇÕES")
    print("="*60)
    print("🌐 Acesse: http://localhost:8000")
    print("💚 Health check: http://localhost:8000/health")
    print("="*60 + "\n")

@app.get("/health")
async def health_check():
    """Endpoint de verificação de saúde do servidor"""
    return {"status": "ok", "message": "Servidor está funcionando"}

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Página inicial - redireciona para login ou dashboard"""
    from fastapi.responses import RedirectResponse
    from jose import JWTError, jwt
    from config import settings
    
    # Verificar se há token de autenticação no cookie
    token = request.cookies.get("access_token")
    if token:
        try:
            # Validar token sem consultar banco
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            if payload.get("sub"):
                # Token válido, redirecionar para dashboard
                return RedirectResponse(url="/dashboard", status_code=302)
        except (JWTError, ValueError, TypeError):
            # Token inválido, redirecionar para login
            pass
    
    # Sem token ou token inválido, redirecionar para login
    return RedirectResponse(url="/auth/login", status_code=302)

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

