"""
Rotas administrativas do sistema
"""
from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.models import Movimentacao, Protocolo, Lote, Caixa, Usuario
from app.templates_config import templates
from app.auth import get_current_user_from_cookie

router = APIRouter()


@router.post("/limpar-dados")
async def limpar_dados(request: Request, db: Session = Depends(get_db)):
    """Limpa todos os dados do sistema, mantendo apenas o usuário admin"""
    from fastapi import Form
    
    # Verificar se usuário está autenticado
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        raise HTTPException(status_code=401, detail="Usuário não autenticado")
    
    # Verificar confirmação
    form_data = await request.form()
    confirmacao = form_data.get("confirmacao", "").strip()
    
    if confirmacao != "LIMPAR":
        raise HTTPException(status_code=400, detail="Confirmação inválida. Deve digitar 'LIMPAR'.")
    
    try:
        # Ordem de exclusão respeitando foreign keys:
        # 1. Movimentações (referencia usuarios)
        db.query(Movimentacao).delete()
        
        # 2. Protocolos (referencia lotes e usuarios)
        db.query(Protocolo).delete()
        
        # 3. Lotes (referencia usuarios e caixas)
        db.query(Lote).delete()
        
        # 4. Caixas (não referencia nada diretamente)
        db.query(Caixa).delete()
        
        # 5. Usuários - excluir todos exceto o admin padrão
        admin = db.query(Usuario).filter(Usuario.login == "admin").first()
        if admin:
            admin_id = admin.id
            db.query(Usuario).filter(Usuario.id != admin_id).delete()
        else:
            # Se não tem admin, manter apenas o primeiro usuário ativo
            primeiro_usuario = db.query(Usuario).first()
            if primeiro_usuario:
                primeiro_id = primeiro_usuario.id
                db.query(Usuario).filter(Usuario.id != primeiro_id).delete()
        
        # Resetar autoincrement dos IDs (SQLite)
        try:
            db.execute(text("DELETE FROM sqlite_sequence WHERE name IN ('movimentacoes', 'protocolos', 'lotes', 'caixas', 'usuarios')"))
        except:
            pass  # Pode não existir a tabela sqlite_sequence
        
        db.commit()
        
        return RedirectResponse(url="/dashboard?limpo=true", status_code=302)
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao limpar dados: {str(e)}")


@router.get("/limpar-dados")
async def limpar_dados_page(request: Request, db: Session = Depends(get_db)):
    """Página de confirmação para limpar dados"""
    
    # Verificar se usuário está autenticado
    usuario_atual = get_current_user_from_cookie(request, db)
    if not usuario_atual:
        raise HTTPException(status_code=401, detail="Usuário não autenticado")
    
    # Contar registros
    total_caixas = db.query(Caixa).count()
    total_lotes = db.query(Lote).count()
    total_protocolos = db.query(Protocolo).count()
    total_movimentacoes = db.query(Movimentacao).count()
    total_usuarios = db.query(Usuario).count()
    
    context = {
        "request": request,
        "total_caixas": total_caixas,
        "total_lotes": total_lotes,
        "total_protocolos": total_protocolos,
        "total_movimentacoes": total_movimentacoes,
        "total_usuarios": total_usuarios
    }
    
    return templates.TemplateResponse("admin/limpar_dados.html", context)

