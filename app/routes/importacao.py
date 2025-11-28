"""
Rotas para importação de dados via Excel
"""
from fastapi import APIRouter, Depends, Request, Form, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional, Dict, List, Any
from datetime import datetime, date as date_type
from io import BytesIO
import openpyxl
import re
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from app.database import get_db
from app.models import Caixa, Lote, Protocolo, Movimentacao, Usuario
from app.auth import get_current_user_from_cookie, get_password_hash
from app.templates_config import templates
from app.utils.lotes import gerar_numero_lote

router = APIRouter()


def parse_date_value(value) -> Optional[datetime]:
    """Tenta converter valor para datetime com vários formatos"""
    if value is None:
        return None
    
    # Se já é datetime
    if isinstance(value, datetime):
        return value
    
    # Se é date, converter para datetime
    if isinstance(value, date_type):
        return datetime.combine(value, datetime.min.time())
    
    # Se tem atributo date (datetime do Excel)
    if hasattr(value, 'date') and hasattr(value, 'time'):
        try:
            if isinstance(value, datetime):
                return value
            # Tentar converter timestamp
            if hasattr(value, 'timestamp'):
                try:
                    return datetime.fromtimestamp(value.timestamp())
                except:
                    pass
        except:
            pass
    
    # Tentar converter string
    if isinstance(value, str):
        value = value.strip()
        if not value or value.lower() in ['none', 'null', '']:
            return None
        
        # Lista de formatos suportados (mais completo)
        formatos = [
            "%Y-%m-%d %H:%M:%S",
            "%d/%m/%Y %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%d/%m/%Y %H:%M",
            "%Y/%m/%d %H:%M:%S",
            "%d-%m-%Y %H:%M:%S",
            "%d.%m.%Y %H:%M:%S",
            "%Y-%m-%d",
            "%d/%m/%Y",
            "%d-%m-%Y",
            "%Y/%m/%d",
            "%d.%m.%Y",
            "%d.%m.%y",
            "%d/%m/%y",
            "%d-%m-%y",
            "%d/%m/%y %H:%M",  # Formato brasileiro com hora (2 dígitos no ano)
            "%d-%m-%y %H:%M",
            "%d/%m/%y %H:%M:%S",
            "%d-%m-%y %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M",
        ]
        
        for fmt in formatos:
            try:
                dt = datetime.strptime(value, fmt)
                # Se não tem hora, adicionar meia-noite
                if "%H" not in fmt:
                    dt = dt.replace(hour=0, minute=0, second=0)
                return dt
            except ValueError:
                continue
        
        # Tentar parsear datas com formato mais flexível (ex: "29/5/24 12:29")
        # Normalizar a string removendo espaços extras
        value_normalized = " ".join(value.split())
        
        # Tentar parsear com regex ou método alternativo
        import re
        # Padrão: DD/M/YY HH:MM ou DD/MM/YY HH:MM
        date_pattern = r'(\d{1,2})/(\d{1,2})/(\d{2,4})\s+(\d{1,2}):(\d{2})(?::(\d{2}))?'
        match = re.match(date_pattern, value_normalized)
        if match:
            try:
                dia, mes, ano, hora, minuto = match.groups()[:5]
                segundo = match.group(6) if match.group(6) else "00"
                
                # Converter ano de 2 dígitos para 4 dígitos
                ano_int = int(ano)
                if ano_int < 100:
                    # Assumir anos 00-99 como 2000-2099
                    ano_int = 2000 + ano_int
                
                dt = datetime(
                    year=ano_int,
                    month=int(mes),
                    day=int(dia),
                    hour=int(hora),
                    minute=int(minuto),
                    second=int(segundo)
                )
                return dt
            except (ValueError, AttributeError):
                pass
    
    return None


def create_template_xlsx() -> BytesIO:
    """Cria arquivo Excel modelo para importação"""
    wb = openpyxl.Workbook()
    
    # Remover planilha padrão
    if "Sheet" in wb.sheetnames:
        wb.remove(wb["Sheet"])
    
    # ========== PLANILHA CAIXAS ==========
    ws_caixas = wb.create_sheet("Caixas")
    headers_caixas = ["Numero", "Descricao"]
    ws_caixas.append(headers_caixas)
    
    # Formatação cabeçalho
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    for col in range(1, len(headers_caixas) + 1):
        cell = ws_caixas.cell(row=1, column=col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # Largura das colunas
    ws_caixas.column_dimensions['A'].width = 20
    ws_caixas.column_dimensions['B'].width = 40
    
    # Linha de exemplo
    ws_caixas.append(["CAIXA-001", "Caixa de arquivo 001"])
    
    # ========== PLANILHA LOTES ==========
    ws_lotes = wb.create_sheet("Lotes")
    # Nota: O número do lote será gerado automaticamente pelo sistema
    headers_lotes = ["Numero_Caixa", "Data_Abertura", "Data_Fechamento", "Usuario_Login", "Status", "Observacoes"]
    ws_lotes.append(headers_lotes)
    
    # Adicionar nota informativa na primeira linha
    ws_lotes.insert_rows(1)
    nota_cell = ws_lotes.cell(row=1, column=1)
    nota_cell.value = "NOTA: O número do lote será gerado automaticamente pelo sistema seguindo o padrão 'Lote - X (DD-MM-AA)'"
    nota_cell.font = Font(italic=True, color="0066CC")
    nota_cell.alignment = Alignment(wrap_text=True)
    ws_lotes.merge_cells(f'A1:F1')
    
    for col in range(2, len(headers_lotes) + 2):
        cell = ws_lotes.cell(row=2, column=col-1)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    ws_lotes.column_dimensions['A'].width = 20
    ws_lotes.column_dimensions['B'].width = 18
    ws_lotes.column_dimensions['C'].width = 18
    ws_lotes.column_dimensions['D'].width = 20
    ws_lotes.column_dimensions['E'].width = 15
    ws_lotes.column_dimensions['F'].width = 40
    
    # Linha de exemplo (sem o número, será gerado automaticamente)
    ws_lotes.append(["CAIXA-001", "2025-11-27", "", "admin", "aberto", "Exemplo de lote"])
    
    # ========== PLANILHA PROTOCOLOS ==========
    ws_protocolos = wb.create_sheet("Protocolos")
    headers_protocolos = ["Numero_do_Atendimento", "Numero_Lote", "Data_Atendimento", "Usuario_Login", "Cliente_Paciente", "Observacoes"]
    ws_protocolos.append(headers_protocolos)
    
    for col in range(1, len(headers_protocolos) + 1):
        cell = ws_protocolos.cell(row=1, column=col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    ws_protocolos.column_dimensions['A'].width = 25
    ws_protocolos.column_dimensions['B'].width = 30
    ws_protocolos.column_dimensions['C'].width = 20
    ws_protocolos.column_dimensions['D'].width = 20
    ws_protocolos.column_dimensions['E'].width = 30
    ws_protocolos.column_dimensions['F'].width = 40
    
    # Linha de exemplo
    ws_protocolos.append(["1234567890123", "Lote - 1 (27-11-25)", "2025-11-27 14:30:00", "admin", "João Silva", "Exemplo de protocolo"])
    
    # Salvar em BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output


@router.get("/", response_class=HTMLResponse)
async def importacao_page(request: Request):
    """Página de importação de dados"""
    context = {"request": request}
    return templates.TemplateResponse("importacao/index.html", context)


@router.get("/template/download")
async def download_template():
    """Download do arquivo modelo Excel"""
    xlsx_buffer = create_template_xlsx()
    
    return StreamingResponse(
        xlsx_buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=modelo_importacao.xlsx"
        }
    )


@router.post("/upload")
async def upload_and_import(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Processa upload e importa dados do Excel - Transação atômica (tudo ou nada)"""
    from app.auth import get_current_user_from_cookie
    
    # Inicializar resultados antes de qualquer operação
    resultados = {
        "caixas": {"criadas": 0, "erros": []},
        "lotes": {"criados": 0, "erros": []},
        "protocolos": {"criados": 0, "erros": []},
        "usuarios_criados": 0
    }
    
    try:
        # Verificar extensão
        if not file.filename or not file.filename.endswith(('.xlsx', '.xls')):
            return templates.TemplateResponse(
                "importacao/index.html",
                {
                    "request": request,
                    "error": "Formato inválido! Use arquivos .xlsx ou .xls",
                    "resultados": resultados
                },
                status_code=400
            )
        
        # Obter usuário atual
        usuario_atual = get_current_user_from_cookie(request, db)
        if not usuario_atual:
            admin = db.query(Usuario).filter(Usuario.ativo == True).first()
            if not admin:
                raise HTTPException(status_code=401, detail="Nenhum usuário ativo encontrado")
            usuario_atual = admin
        
        # Ler arquivo
        try:
            contents = await file.read()
            wb = openpyxl.load_workbook(BytesIO(contents), data_only=True)
        except Exception as e:
            return templates.TemplateResponse(
                "importacao/index.html",
                {
                    "request": request,
                    "error": f"Erro ao ler arquivo Excel: {str(e)}",
                    "resultados": resultados
                },
                status_code=400
            )
        
        # ========== FASE 1: VALIDAÇÃO COMPLETA ANTES DE IMPORTAR ==========
        # Estruturas para armazenar dados validados
        caixas_validas = []
        lotes_validos = []
        protocolos_validos = []
        
        # Mapa para referências
        caixas_existentes = {caixa.numero: caixa.id for caixa in db.query(Caixa).all()}
        lotes_existentes = {lote.numero: lote.id for lote in db.query(Lote).all()}
        # Não precisa mais verificar protocolos existentes (permite duplicatas)
        usuarios_existentes = {usuario.login: usuario.id for usuario in db.query(Usuario).all()}
        
        # Mapa temporário para caixas que serão criadas
        novas_caixas = {}
        
        # Mapa temporário para usuários que serão criados
        usuarios_para_criar = {}  # login -> dados do usuário
        
        # Inicializar mapa de números originais de lotes (sempre existe, mesmo que vazio)
        lotes_numero_original_map = {}  # numero_original -> indice_na_lista
        
        def obter_ou_criar_usuario(login: str):
            """Obtém usuário existente ou marca para criação automática"""
            login = login.strip()
            if not login:
                return None
            
            # Se já existe, retornar ID
            if login in usuarios_existentes:
                return usuarios_existentes[login]
            
            # Se já está marcado para criar, retornar referência
            if login in usuarios_para_criar:
                return f"__USUARIO_NOVO_{login}__"
            
            # Marcar para criar
            usuarios_para_criar[login] = {
                "login": login,
                "nome": login,  # Usar login como nome padrão
                "email": f"{login}@importado.local",  # Email padrão para usuários importados
                "ativo": True
            }
            return f"__USUARIO_NOVO_{login}__"
        
        # ========== VALIDAR CAIXAS ==========
        if "Caixas" in wb.sheetnames:
            ws = wb["Caixas"]
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not row[0]:  # Se número está vazio, pular
                    continue
                
                try:
                    numero = str(row[0]).strip()
                    if not numero:
                        continue
                    
                    # Verificar se já existe no banco
                    if numero in caixas_existentes:
                        resultados["caixas"]["erros"].append(f"Linha {row_idx}: Caixa {numero} já existe no sistema")
                        continue
                    
                    # Verificar duplicatas no arquivo
                    if numero in novas_caixas:
                        resultados["caixas"]["erros"].append(f"Linha {row_idx}: Caixa {numero} duplicada no arquivo")
                        continue
                    
                    novas_caixas[numero] = row_idx
                    caixas_validas.append({
                        "numero": numero,
                        "descricao": str(row[1]).strip() if len(row) > 1 and row[1] else None,
                        "row_idx": row_idx
                    })
                except Exception as e:
                    resultados["caixas"]["erros"].append(f"Linha {row_idx}: {str(e)}")
        
        # ========== VALIDAR LOTES ==========
        if "Lotes" in wb.sheetnames:
            ws = wb["Lotes"]
            # Pular primeira linha se for a nota informativa
            primeira_linha = ws.cell(row=1, column=1).value
            tem_nota = primeira_linha and "NOTA" in str(primeira_linha).upper()
            
            # Definir linha dos cabeçalhos e linha inicial dos dados
            header_row_num = 2 if tem_nota else 1
            start_row = 3 if tem_nota else 2
            
            # Ler cabeçalhos para mapear colunas dinamicamente
            header_row = list(ws.iter_rows(min_row=header_row_num, max_row=header_row_num, values_only=True))[0]
            header_map = {}
            for idx, header in enumerate(header_row):
                if header:
                    header_str = str(header).strip().lower()
                    if "caixa" in header_str and "numero" in header_str:
                        header_map["caixa"] = idx
                    elif "abertura" in header_str:
                        header_map["data_abertura"] = idx
                    elif "fechamento" in header_str:
                        header_map["data_fechamento"] = idx
                    elif "usuario" in header_str or "login" in header_str:
                        header_map["usuario"] = idx
                    elif "status" in header_str:
                        header_map["status"] = idx
                    elif "observacao" in header_str:
                        header_map["observacoes"] = idx
            
            # Verificar se há uma coluna "Numero" extra no início (número original do lote)
            default_offset = 0
            numero_original_idx = None
            if header_row and len(header_row) > 0:
                first_col = str(header_row[0]).strip().lower() if header_row[0] else ""
                # Se primeira coluna é "Numero" e não "Numero_Caixa", então há offset e guardar índice
                if first_col == "numero" or (first_col.startswith("numero") and "caixa" not in first_col and "lote" not in first_col):
                    numero_original_idx = 0
                    default_offset = 1
                elif "numero" in first_col and "lote" not in first_col and "caixa" not in first_col:
                    numero_original_idx = 0
                    default_offset = 1
            
            # Definir índices das colunas (usar mapeamento se disponível, senão usar offset)
            caixa_idx = header_map.get("caixa", 0 + default_offset)
            data_abertura_idx = header_map.get("data_abertura", 1 + default_offset)
            data_fechamento_idx = header_map.get("data_fechamento", 2 + default_offset)
            usuario_idx = header_map.get("usuario", 3 + default_offset)
            status_idx = header_map.get("status", 4 + default_offset)
            observacoes_idx = header_map.get("observacoes", 5 + default_offset)
            
            for row_idx, row in enumerate(ws.iter_rows(min_row=start_row, values_only=True), start=start_row):
                # Verificar se linha está vazia
                if not any(row):
                    continue
                
                try:
                    # Validar caixa se fornecida
                    caixa_numero = None
                    if len(row) > caixa_idx and row[caixa_idx]:
                        caixa_numero = str(row[caixa_idx]).strip()
                        if caixa_numero:
                            # Verificar se existe no banco ou será criada
                            if caixa_numero not in caixas_existentes and caixa_numero not in novas_caixas:
                                resultados["lotes"]["erros"].append(f"Linha {row_idx}: Caixa '{caixa_numero}' não encontrada (deve estar na planilha Caixas)")
                                continue
                    
                    # Validar data de abertura (obrigatória)
                    if len(row) <= data_abertura_idx or not row[data_abertura_idx]:
                        resultados["lotes"]["erros"].append(f"Linha {row_idx}: Data de abertura é obrigatória")
                        continue
                    
                    data_abertura = parse_date_value(row[data_abertura_idx])
                    if not data_abertura:
                        resultados["lotes"]["erros"].append(f"Linha {row_idx}: Data de abertura inválida: {row[data_abertura_idx]}")
                        continue
                    
                    # Validar data de fechamento (opcional)
                    data_fechamento = None
                    if len(row) > data_fechamento_idx and row[data_fechamento_idx]:
                        data_fechamento = parse_date_value(row[data_fechamento_idx])
                        if not data_fechamento:
                            resultados["lotes"]["erros"].append(f"Linha {row_idx}: Data de fechamento inválida: {row[data_fechamento_idx]}")
                            continue
                    
                    # Validar usuário (criar automaticamente se não existir)
                    usuario_id = None
                    if len(row) > usuario_idx and row[usuario_idx]:
                        login_usuario = str(row[usuario_idx]).strip()
                        if login_usuario:
                            usuario_ref = obter_ou_criar_usuario(login_usuario)
                            if usuario_ref:
                                # Se for referência de novo usuário, guardar para criar depois
                                if isinstance(usuario_ref, str) and usuario_ref.startswith("__USUARIO_NOVO_"):
                                    lotes_validos.append({
                                        "caixa_numero": caixa_numero,
                                        "data_abertura": data_abertura,
                                        "data_fechamento": data_fechamento,
                                        "usuario_login": login_usuario,  # Guardar login para criar depois
                                        "status": str(row[status_idx]).strip().lower() if len(row) > status_idx and row[status_idx] else "aberto",
                                        "observacoes": str(row[observacoes_idx]).strip() if len(row) > observacoes_idx and row[observacoes_idx] else None,
                                        "row_idx": row_idx
                                    })
                                else:
                                    lotes_validos.append({
                                        "caixa_numero": caixa_numero,
                                        "data_abertura": data_abertura,
                                        "data_fechamento": data_fechamento,
                                        "usuario_id": usuario_ref,
                                        "status": str(row[status_idx]).strip().lower() if len(row) > status_idx and row[status_idx] else "aberto",
                                        "observacoes": str(row[observacoes_idx]).strip() if len(row) > observacoes_idx and row[observacoes_idx] else None,
                                        "row_idx": row_idx
                                    })
                                continue
                    else:
                        usuario_id = usuario_atual.id
                    
                    # Guardar número original se existir
                    numero_original = None
                    if numero_original_idx is not None and len(row) > numero_original_idx and row[numero_original_idx]:
                        numero_original = str(row[numero_original_idx]).strip()
                    
                    lote_idx = len(lotes_validos)  # Índice na lista de lotes válidos
                    lotes_validos.append({
                        "caixa_numero": caixa_numero,
                        "data_abertura": data_abertura,
                        "data_fechamento": data_fechamento,
                        "usuario_id": usuario_id,
                        "status": str(row[status_idx]).strip().lower() if len(row) > status_idx and row[status_idx] else "aberto",
                        "observacoes": str(row[observacoes_idx]).strip() if len(row) > observacoes_idx and row[observacoes_idx] else None,
                        "row_idx": row_idx,
                        "numero_original": numero_original  # Guardar número original para referência
                    })
                    
                    # Mapear número original para o índice do lote
                    if numero_original:
                        lotes_numero_original_map[numero_original] = lote_idx
                except Exception as e:
                    resultados["lotes"]["erros"].append(f"Linha {row_idx}: {str(e)}")
        
        # ========== VALIDAR PROTOCOLOS ==========
        if "Protocolos" in wb.sheetnames:
            ws = wb["Protocolos"]
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not row[0]:  # Se código de barras está vazio, pular
                    continue
                
                try:
                    codigo_barras = str(row[0]).strip()
                    if not codigo_barras:
                        continue
                    
                    # Validar lote (obrigatório)
                    if not row[1]:
                        resultados["protocolos"]["erros"].append(f"Linha {row_idx}: Número do lote é obrigatório")
                        continue
                    
                    numero_lote = str(row[1]).strip()
                    # Verificar se lote existe no banco ou será criado nesta importação
                    lote_encontrado = False
                    lote_indice = None
                    
                    if numero_lote in lotes_existentes:
                        # Lote já existe no banco
                        lote_encontrado = True
                    elif numero_lote in lotes_numero_original_map:
                        # Lote será criado e o número corresponde ao número original
                        lote_indice = lotes_numero_original_map[numero_lote]
                        lote_encontrado = True
                    elif len(lotes_validos) == 0:
                        # Não há lotes para criar e não existe no banco
                        resultados["protocolos"]["erros"].append(
                            f"Linha {row_idx}: Lote '{numero_lote}' não encontrado no sistema e não há lotes sendo criados. "
                            "Os protocolos devem referenciar lotes que já existem ou que estão sendo criados na mesma importação."
                        )
                        continue
                    else:
                        # Lote será criado mas não foi encontrado no mapa (pode ser número diferente)
                        # Vamos permitir e tentar encontrar na criação pelo número original
                        lote_encontrado = True  # Permitir, será resolvido na criação
                    
                    # Validar data de atendimento (obrigatória)
                    if not row[2]:
                        resultados["protocolos"]["erros"].append(f"Linha {row_idx}: Data de atendimento é obrigatória")
                        continue
                    
                    data_atendimento = parse_date_value(row[2])
                    if not data_atendimento:
                        resultados["protocolos"]["erros"].append(f"Linha {row_idx}: Data de atendimento inválida: {row[2]}")
                        continue
                    
                    # Validar usuário (criar automaticamente se não existir)
                    usuario_protocolo_id = None
                    usuario_protocolo_login = None
                    if row[3]:
                        login_usuario = str(row[3]).strip()
                        if login_usuario:
                            usuario_ref = obter_ou_criar_usuario(login_usuario)
                            if usuario_ref:
                                # Se for referência de novo usuário, guardar login para criar depois
                                if isinstance(usuario_ref, str) and usuario_ref.startswith("__USUARIO_NOVO_"):
                                    usuario_protocolo_login = login_usuario
                                else:
                                    usuario_protocolo_id = usuario_ref
                            else:
                                usuario_protocolo_id = usuario_atual.id
                    else:
                        usuario_protocolo_id = usuario_atual.id
                    
                    protocolos_validos.append({
                        "codigo_barras": codigo_barras,
                        "numero_lote": numero_lote,
                        "numero_lote_original": numero_lote,  # Guardar número original para referência
                        "lote_indice": lote_indice,  # Índice do lote se encontrado no mapa
                        "data_atendimento": data_atendimento,
                        "usuario_id": usuario_protocolo_id,
                        "usuario_login": usuario_protocolo_login,  # Guardar login se for criar usuário
                        "cliente_paciente": str(row[4]).strip() if len(row) > 4 and row[4] else None,
                        "observacoes": str(row[5]).strip() if len(row) > 5 and row[5] else None,
                        "row_idx": row_idx
                    })
                except Exception as e:
                    resultados["protocolos"]["erros"].append(f"Linha {row_idx}: {str(e)}")
        
        # ========== FASE 2: IMPORTAÇÃO (importar tudo que for válido) ==========
        # Mesmo com erros de validação, vamos importar os dados válidos
        # Os erros serão reportados mas não impedirão a importação
        # Primeiro, criar todos os usuários que não existem
        for login, dados_usuario in usuarios_para_criar.items():
            # Verificar novamente se não foi criado entre a validação e agora
            usuario_existente = db.query(Usuario).filter(Usuario.login == login).first()
            if usuario_existente:
                usuarios_existentes[login] = usuario_existente.id
            else:
                # Criar novo usuário com senha padrão
                # Garantir que o email não seja None (gerar padrão se necessário)
                email_usuario = dados_usuario.get("email")
                if not email_usuario:
                    email_usuario = f"{dados_usuario['login']}@importado.local"
                
                # Garantir que o email seja único (se já existir, adicionar número)
                email_base = email_usuario
                counter = 1
                while db.query(Usuario).filter(Usuario.email == email_usuario).first():
                    email_usuario = f"{email_base.split('@')[0]}{counter}@importado.local"
                    counter += 1
                
                novo_usuario = Usuario(
                    nome=dados_usuario["nome"],
                    login=dados_usuario["login"],
                    email=email_usuario,
                    senha_hash=get_password_hash("importacao123"),  # Senha padrão
                    ativo=dados_usuario["ativo"]
                )
                db.add(novo_usuario)
                db.flush()
                usuarios_existentes[login] = novo_usuario.id
                resultados["usuarios_criados"] = resultados.get("usuarios_criados", 0) + 1
        
        # Criar caixas
        for caixa_data in caixas_validas:
            try:
                # Verificar se já foi criada durante a importação
                if caixa_data["numero"] in caixas_existentes:
                    continue
                
                caixa = Caixa(
                    numero=caixa_data["numero"],
                    descricao=caixa_data["descricao"],
                    status="aberta"
                )
                db.add(caixa)
                db.flush()
                caixas_existentes[caixa_data["numero"]] = caixa.id
                
                # Registrar movimentação
                mov = Movimentacao(
                    tipo="caixa_criada",
                    entidade_tipo="caixa",
                    entidade_id=caixa.id,
                    descricao=f"Caixa {caixa_data['numero']} criada via importação",
                    usuario_id=usuario_atual.id,
                    dados_novos={"numero": caixa_data["numero"]}
                )
                db.add(mov)
                resultados["caixas"]["criadas"] += 1
            except Exception as e:
                resultados["caixas"]["erros"].append(
                    f"Linha {caixa_data.get('row_idx', '?')}: Erro ao criar caixa {caixa_data['numero']}: {str(e)}. Ignorado."
                )
                try:
                    db.flush()
                except:
                    pass
                continue
        
        # Criar lotes e mapear números gerados
        # Mapeamento: número original -> número do lote criado
        lotes_numero_original_para_criado = {}
        for idx, lote_data in enumerate(lotes_validos):
            try:
                caixa_id = None
                if lote_data.get("caixa_numero"):
                    caixa_id = caixas_existentes.get(lote_data["caixa_numero"])
                
                # Resolver ID do usuário (pode ter sido criado ou já existir)
                usuario_lote_id = lote_data.get("usuario_id")
                if not usuario_lote_id and lote_data.get("usuario_login"):
                    usuario_lote_id = usuarios_existentes.get(lote_data["usuario_login"])
                
                # Usar número original do arquivo se existir, senão gerar automaticamente
                numero_original = lote_data.get("numero_original")
                if numero_original:
                    # Usar exatamente como está no arquivo
                    numero_lote = str(numero_original).strip()
                else:
                    # Só gerar automaticamente se não houver número no arquivo
                    numero_lote = gerar_numero_lote(db, lote_data["data_abertura"])
                
                lote = Lote(
                    numero=numero_lote,
                    usuario_criador_id=usuario_lote_id,
                    caixa_id=caixa_id,
                    data_criacao=lote_data["data_abertura"],
                    data_fechamento=lote_data.get("data_fechamento"),
                    status=lote_data.get("status", "aberto"),
                    observacoes=lote_data.get("observacoes")
                )
                db.add(lote)
                db.flush()
                lotes_existentes[numero_lote] = lote.id
                
                # Mapear número original para o número usado (que pode ser o original do arquivo ou gerado)
                numero_original = lote_data.get("numero_original")
                if numero_original:
                    # Normalizar o número original (remover espaços, converter para string)
                    numero_original_str = str(numero_original).strip()
                    # Mapear número original para o número usado (que é o próprio original se veio do arquivo)
                    lotes_numero_original_para_criado[numero_original_str] = numero_lote
                    # Também mapear sem espaços para facilitar busca
                    lotes_numero_original_para_criado[numero_original_str.replace(" ", "")] = numero_lote
                # Também mapear pelo índice do lote (caso o protocolo use o índice da linha)
                lote_idx_str = str(idx + 1)  # +1 porque índices começam em 0
                if lote_idx_str not in lotes_numero_original_para_criado:
                    lotes_numero_original_para_criado[lote_idx_str] = numero_lote
                
                # Registrar movimentação
                mov = Movimentacao(
                    tipo="lote_criado",
                    entidade_tipo="lote",
                    entidade_id=lote.id,
                    descricao=f"Lote {numero_lote} criado via importação",
                    usuario_id=usuario_lote_id,
                    dados_novos={"numero": numero_lote}
                )
                db.add(mov)
                resultados["lotes"]["criados"] += 1
            except Exception as e:
                resultados["lotes"]["erros"].append(
                    f"Linha {lote_data.get('row_idx', '?')}: Erro ao criar lote: {str(e)}. Ignorado."
                )
                try:
                    db.flush()
                except:
                    pass
                continue
        
        # Criar protocolos
        for protocolo_data in protocolos_validos:
            numero_lote_ref = str(protocolo_data["numero_lote"]).strip()
            lote_id = None
            
            # 1. Tentar buscar pelo número original (se foi mapeado)
            # Primeiro verificar correspondência exata
            if numero_lote_ref in lotes_numero_original_para_criado:
                numero_lote_gerado = lotes_numero_original_para_criado[numero_lote_ref]
                lote_id = lotes_existentes.get(numero_lote_gerado)
            
            # 2. Se não encontrou, tentar busca flexível pelo número original (caso espaços/caracteres extras)
            if not lote_id:
                for num_orig, num_gerado in lotes_numero_original_para_criado.items():
                    if str(num_orig).strip() == numero_lote_ref or str(num_orig).strip() == numero_lote_ref.strip():
                        lote_id = lotes_existentes.get(num_gerado)
                        if lote_id:
                            break
            
            # 3. Se tem índice do lote, usar o mapeamento direto
            if not lote_id and protocolo_data.get("lote_indice") is not None:
                idx_lote = protocolo_data["lote_indice"]
                if idx_lote < len(lotes_validos):
                    numero_original = lotes_validos[idx_lote].get("numero_original")
                    if numero_original and str(numero_original).strip() in lotes_numero_original_para_criado:
                        numero_lote_gerado = lotes_numero_original_para_criado[str(numero_original).strip()]
                        lote_id = lotes_existentes.get(numero_lote_gerado)
                    # Se não encontrou pelo número original, tentar pelo índice direto
                    # (buscar na lista de lotes criados pela ordem)
                    elif idx_lote < len(lotes_validos):
                        # Pegar o número gerado pelo índice
                        lote_criado_lista = list(lotes_existentes.keys())
                        if idx_lote < len(lote_criado_lista):
                            numero_lote_por_indice = lote_criado_lista[idx_lote]
                            lote_id = lotes_existentes.get(numero_lote_por_indice)
            
            # 4. Tentar buscar diretamente no banco existente pelo número fornecido
            if not lote_id and numero_lote_ref in lotes_existentes:
                lote_id = lotes_existentes[numero_lote_ref]
            
            # 5. Busca flexível pelo número original (comparação parcial e extração de números)
            if not lote_id:
                num_ref_str = numero_lote_ref.strip()
                
                for num_orig, num_gerado in lotes_numero_original_para_criado.items():
                    num_orig_str = str(num_orig).strip()
                    
                    # Comparação exata ignorando espaços
                    if num_orig_str == num_ref_str:
                        lote_id = lotes_existentes.get(num_gerado)
                        if lote_id:
                            break
                    
                    # Comparação parcial (caso o número esteja dentro de uma string maior)
                    if num_ref_str in num_orig_str or num_orig_str in num_ref_str:
                        lote_id = lotes_existentes.get(num_gerado)
                        if lote_id:
                            break
                    
                    # Busca por número extraído do número original (ex: "2" em "Lote Arquivo - 2")
                    # Extrair todos os números do número original
                    numeros_orig = re.findall(r'\d+', num_orig_str)
                    # Extrair todos os números da referência
                    numeros_ref = re.findall(r'\d+', num_ref_str) if re.search(r'\d', num_ref_str) else [num_ref_str]
                    
                    # Verificar se algum número da referência está nos números do original
                    for num_ref in numeros_ref:
                        if num_ref in numeros_orig or any(num_ref == num for num in numeros_orig):
                            lote_id = lotes_existentes.get(num_gerado)
                            if lote_id:
                                break
                    
                    if lote_id:
                        break
            
            # 6. Tentar buscar pelo índice sequencial (se o protocolo referencia '1', '2', etc.)
            if not lote_id:
                try:
                    # Tentar converter o número de referência para índice
                    idx_ref = int(numero_lote_ref) - 1  # -1 porque índices começam em 0
                    if 0 <= idx_ref < len(lotes_validos):
                        # Buscar o lote correspondente pelo índice na lista de lotes válidos
                        lote_valido = lotes_validos[idx_ref]
                        # Tentar encontrar o número original desse lote
                        num_orig_valido = str(lote_valido.get("numero_original", "")).strip()
                        if num_orig_valido in lotes_numero_original_para_criado:
                            numero_lote_gerado = lotes_numero_original_para_criado[num_orig_valido]
                            lote_id = lotes_existentes.get(numero_lote_gerado)
                        # Se não encontrou pelo número original, buscar pelo índice nos lotes criados
                        if not lote_id:
                            # Pegar o lote criado na mesma posição
                            lotes_criados_lista = list(lotes_existentes.items())
                            if idx_ref < len(lotes_criados_lista):
                                _, lote_id = lotes_criados_lista[idx_ref]
                except (ValueError, IndexError):
                    # Se não conseguiu converter para número, ignorar esta tentativa
                    pass
            
            # 7. Última tentativa: buscar pelo número gerado (caso o protocolo esteja usando o número gerado)
            if not lote_id:
                # Verificar se o número fornecido corresponde a algum número gerado
                for num_gerado, lote_id_temp in lotes_existentes.items():
                    if numero_lote_ref in str(num_gerado) or str(num_gerado) == numero_lote_ref:
                        lote_id = lote_id_temp
                        break
            
            if not lote_id:
                # Não encontrou o lote - adicionar erro e pular este protocolo
                resultados["protocolos"]["erros"].append(
                    f"Linha {protocolo_data['row_idx']}: Lote '{numero_lote_ref}' não encontrado. Protocolo ignorado."
                )
                continue
            
            try:
                codigo_barras = protocolo_data["codigo_barras"]
                # Resolver ID do usuário (pode ter sido criado ou já existir)
                usuario_protocolo_id = protocolo_data.get("usuario_id")
                if not usuario_protocolo_id and protocolo_data.get("usuario_login"):
                    usuario_protocolo_id = usuarios_existentes.get(protocolo_data["usuario_login"])
                
                protocolo = Protocolo(
                    codigo_barras=codigo_barras,
                    numero_protocolo=codigo_barras,
                    lote_id=lote_id,
                    data_atendimento=protocolo_data["data_atendimento"],
                    data_cadastro=protocolo_data["data_atendimento"],
                    cliente_paciente=protocolo_data.get("cliente_paciente"),
                    observacoes=protocolo_data.get("observacoes"),
                    usuario_cadastro_id=usuario_protocolo_id
                )
                db.add(protocolo)
                db.flush()
                
                # Atualizar contador do lote
                lote = db.query(Lote).filter(Lote.id == lote_id).first()
                if lote:
                    lote.quantidade_protocolos = (lote.quantidade_protocolos or 0) + 1
                
                # Registrar movimentação
                mov = Movimentacao(
                    tipo="protocolo_cadastrado",
                    entidade_tipo="protocolo",
                    entidade_id=protocolo.id,
                    descricao=f"Protocolo {codigo_barras} cadastrado via importação no lote {protocolo_data['numero_lote']}",
                    usuario_id=usuario_protocolo_id,
                    dados_novos={"codigo_barras": codigo_barras, "lote_id": lote_id}
                )
                db.add(mov)
                resultados["protocolos"]["criados"] += 1
            except Exception as e:
                # Capturar erros durante a criação (ex: duplicatas, constraints, etc.)
                # Não fazer rollback - apenas pular este protocolo e continuar
                resultados["protocolos"]["erros"].append(
                    f"Linha {protocolo_data['row_idx']}: Erro ao criar protocolo {codigo_barras}: {str(e)}. Ignorado."
                )
                # Tentar fazer flush para limpar objetos pendentes
                try:
                    db.flush()
                except:
                    pass
                continue
        
        # Commit único de tudo
        db.commit()
        
        # Preparar mensagem de sucesso/aviso
        total_criados = (
            resultados["caixas"]["criadas"] +
            resultados["lotes"]["criados"] +
            resultados["protocolos"]["criados"]
        )
        
        total_erros = (
            len(resultados["caixas"]["erros"]) +
            len(resultados["lotes"]["erros"]) +
            len(resultados["protocolos"]["erros"])
        )
        
        if total_criados > 0:
            success_message = f"Importação concluída! {total_criados} registro(s) criado(s) com sucesso."
            if resultados.get("usuarios_criados", 0) > 0:
                success_message += f" {resultados['usuarios_criados']} usuário(s) criado(s) automaticamente."
            if total_erros > 0:
                success_message += f" {total_erros} registro(s) com erro foram ignorados (veja detalhes abaixo)."
        else:
            success_message = "Nenhum registro foi importado. Verifique os erros abaixo."
        
        return templates.TemplateResponse(
            "importacao/index.html",
            {
                "request": request,
                "success": success_message if total_criados > 0 else None,
                "error": success_message if total_criados == 0 else None,
                "resultados": resultados
            }
        )
        
    except Exception as e:
        # Rollback de tudo em caso de erro
        db.rollback()
        import traceback
        error_traceback = traceback.format_exc()
        print(f"ERRO NA IMPORTAÇÃO: {error_traceback}")  # Log do erro completo
        
        return templates.TemplateResponse(
            "importacao/index.html",
            {
                "request": request,
                "error": f"Erro durante a importação: {str(e)}. Nenhum dado foi importado. Detalhes: {error_traceback[:500]}",
                "resultados": resultados if 'resultados' in locals() else {
                    "caixas": {"criadas": 0, "erros": []},
                    "lotes": {"criados": 0, "erros": []},
                    "protocolos": {"criados": 0, "erros": []}
                }
            },
            status_code=500
        )
