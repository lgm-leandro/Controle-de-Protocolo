"""
Utilitários para geração de etiquetas em PDF
"""
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import black
from io import BytesIO
from datetime import datetime


def gerar_etiqueta_lote_pdf(
    numero_lote: str,
    numero_caixa: str = None,
    data_criacao: datetime = None,
    usuario_nome: str = None,
    usuario_email: str = None
) -> BytesIO:
    """
    Gera PDF de etiqueta para lote no tamanho 50x25mm
    
    Args:
        numero_lote: Número do lote (ex: "Lote Arquivo - 741")
        numero_caixa: Número da caixa (ex: "37")
        data_criacao: Data de criação do lote
        usuario_nome: Nome do usuário
        usuario_email: Email do usuário (usado se nome não disponível)
    
    Returns:
        BytesIO: Buffer com o PDF gerado
    """
    # Tamanho da etiqueta: 50mm x 25mm
    width = 50 * mm
    height = 25 * mm
    
    # Criar buffer para o PDF
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=(width, height))
    
    # Configurações
    c.setTitle(f"Etiqueta - {numero_lote}")
    
    # Margens (pequenas para aproveitar o espaço)
    margin_left = 2 * mm
    margin_right = 2 * mm
    margin_top = 2 * mm
    margin_bottom = 2 * mm
    
    # Área útil
    usable_width = width - margin_left - margin_right
    usable_height = height - margin_top - margin_bottom
    
    # Cor preta
    c.setFillColor(black)
    
    # 1. NÚMERO DO LOTE (grande, centralizado no topo)
    c.setFont("Helvetica-Bold", 11)
    text_width = c.stringWidth(numero_lote, "Helvetica-Bold", 11)
    x_lote = margin_left + (usable_width - text_width) / 2
    y_lote = height - margin_top - 5 * mm
    c.drawString(x_lote, y_lote, numero_lote)
    
    # 2. CAIXA (menor, alinhado à esquerda)
    if numero_caixa:
        c.setFont("Helvetica", 8)
        texto_caixa = f"Caixa: {numero_caixa}"
        c.drawString(margin_left, y_lote - 6 * mm, texto_caixa)
    
    # 3. DATA (menor, alinhado à esquerda)
    if data_criacao:
        c.setFont("Helvetica", 6)
        # Formatar data: MM/DD/YYYY HH:MM:SS AM/PM (formato da imagem)
        data_formatada = data_criacao.strftime("%m/%d/%Y %I:%M:%S %p")
        texto_data = f"Data: {data_formatada}"
        y_data = y_lote - 10 * mm if numero_caixa else y_lote - 6 * mm
        c.drawString(margin_left, y_data, texto_data)
    
    # 4. USUÁRIO (menor, alinhado à esquerda)
    if usuario_nome or usuario_email:
        c.setFont("Helvetica", 6)
        usuario_texto = usuario_email if usuario_email else (usuario_nome if usuario_nome else "")
        if usuario_texto:
            texto_usuario = f"Usuário: {usuario_texto}"
            y_usuario = y_lote - 14 * mm if numero_caixa and data_criacao else (y_lote - 10 * mm if numero_caixa or data_criacao else y_lote - 6 * mm)
            c.drawString(margin_left, y_usuario, texto_usuario)
    
    # Finalizar PDF
    c.save()
    buffer.seek(0)
    
    return buffer

