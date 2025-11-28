"""
Rotas de relatórios
"""
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from sqlalchemy.orm import Session
from datetime import datetime
from io import BytesIO
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

from app.database import get_db
from app.models import Caixa, Lote, Protocolo, Usuario
from app.templates_config import templates

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def relatorios_page(request: Request):
    """Página de relatórios"""
    context = {"request": request}
    return templates.TemplateResponse("relatorios/index.html", context)


def exportar_dados_excel(db: Session):
    """Exporta todos os dados do sistema para Excel no formato do template de importação"""
    wb = openpyxl.Workbook()
    
    # Remover planilha padrão
    if "Sheet" in wb.sheetnames:
        wb.remove(wb["Sheet"])
    
    # Formatação cabeçalho
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    # ========== PLANILHA CAIXAS ==========
    ws_caixas = wb.create_sheet("Caixas")
    headers_caixas = ["Numero", "Descricao"]
    ws_caixas.append(headers_caixas)
    
    # Formatar cabeçalho
    for col in range(1, len(headers_caixas) + 1):
        cell = ws_caixas.cell(row=1, column=col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # Largura das colunas
    ws_caixas.column_dimensions['A'].width = 20
    ws_caixas.column_dimensions['B'].width = 40
    
    # Buscar todas as caixas
    caixas = db.query(Caixa).order_by(Caixa.numero).all()
    for caixa in caixas:
        ws_caixas.append([
            caixa.numero,
            caixa.descricao or ""
        ])
    
    # ========== PLANILHA LOTES ==========
    ws_lotes = wb.create_sheet("Lotes")
    headers_lotes = ["Numero_Caixa", "Data_Abertura", "Data_Fechamento", "Usuario_Login", "Status", "Observacoes"]
    
    # Formatar cabeçalho
    for col in range(1, len(headers_lotes) + 1):
        cell = ws_lotes.cell(row=1, column=col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    ws_lotes.append(headers_lotes)
    
    # Largura das colunas
    ws_lotes.column_dimensions['A'].width = 20
    ws_lotes.column_dimensions['B'].width = 18
    ws_lotes.column_dimensions['C'].width = 18
    ws_lotes.column_dimensions['D'].width = 20
    ws_lotes.column_dimensions['E'].width = 15
    ws_lotes.column_dimensions['F'].width = 40
    
    # Buscar todos os lotes
    lotes = db.query(Lote).order_by(Lote.data_criacao.desc()).all()
    for lote in lotes:
        # Acessar relacionamentos (SQLAlchemy carrega automaticamente)
        numero_caixa = ""
        if lote.caixa_id:
            caixa = db.query(Caixa).filter(Caixa.id == lote.caixa_id).first()
            if caixa:
                numero_caixa = caixa.numero
        
        usuario_login = ""
        if lote.usuario_criador_id:
            usuario = db.query(Usuario).filter(Usuario.id == lote.usuario_criador_id).first()
            if usuario:
                usuario_login = usuario.login
        
        data_abertura = lote.data_criacao.strftime("%Y-%m-%d %H:%M:%S") if lote.data_criacao else ""
        data_fechamento = lote.data_fechamento.strftime("%Y-%m-%d %H:%M:%S") if lote.data_fechamento else ""
        
        ws_lotes.append([
            numero_caixa,
            data_abertura,
            data_fechamento,
            usuario_login,
            lote.status or "aberto",
            lote.observacoes or ""
        ])
    
    # ========== PLANILHA PROTOCOLOS ==========
    ws_protocolos = wb.create_sheet("Protocolos")
    headers_protocolos = ["Numero_do_Atendimento", "Numero_Lote", "Data_Atendimento", "Usuario_Login", "Cliente_Paciente", "Observacoes"]
    
    # Formatar cabeçalho
    for col in range(1, len(headers_protocolos) + 1):
        cell = ws_protocolos.cell(row=1, column=col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    ws_protocolos.append(headers_protocolos)
    
    # Largura das colunas
    ws_protocolos.column_dimensions['A'].width = 25
    ws_protocolos.column_dimensions['B'].width = 30
    ws_protocolos.column_dimensions['C'].width = 20
    ws_protocolos.column_dimensions['D'].width = 20
    ws_protocolos.column_dimensions['E'].width = 30
    ws_protocolos.column_dimensions['F'].width = 40
    
    # Buscar todos os protocolos
    protocolos = db.query(Protocolo).order_by(Protocolo.data_cadastro.desc()).all()
    for protocolo in protocolos:
        # Acessar relacionamentos (SQLAlchemy carrega automaticamente)
        numero_lote = ""
        if protocolo.lote_id:
            lote = db.query(Lote).filter(Lote.id == protocolo.lote_id).first()
            if lote:
                numero_lote = lote.numero
        
        usuario_login = ""
        if protocolo.usuario_cadastro_id:
            usuario = db.query(Usuario).filter(Usuario.id == protocolo.usuario_cadastro_id).first()
            if usuario:
                usuario_login = usuario.login
        
        data_atendimento = protocolo.data_atendimento.strftime("%Y-%m-%d %H:%M:%S") if protocolo.data_atendimento else ""
        
        ws_protocolos.append([
            protocolo.codigo_barras or "",
            numero_lote,
            data_atendimento,
            usuario_login,
            protocolo.cliente_paciente or "",
            protocolo.observacoes or ""
        ])
    
    # Salvar em BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output


@router.get("/exportar")
async def exportar_dados(request: Request, db: Session = Depends(get_db)):
    """Exporta todos os dados do sistema para Excel"""
    xlsx_buffer = exportar_dados_excel(db)
    
    # Nome do arquivo com data/hora
    data_hora = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome_arquivo = f"exportacao_dados_{data_hora}.xlsx"
    
    return StreamingResponse(
        xlsx_buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename={nome_arquivo}"
        }
    )
