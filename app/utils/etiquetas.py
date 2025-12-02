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
    usuario_email: str = None,
    descricao: str = None
) -> BytesIO:
    """
    Gera PDF de etiqueta para lote no tamanho 50x25mm
    
    Args:
        numero_lote: Número do lote (ex: "Lote Arquivo - 741")
        numero_caixa: Número da caixa (ex: "37")
        data_criacao: Data de criação do lote
        usuario_nome: Nome do usuário
        usuario_email: Email do usuário (usado se nome não disponível)
        descricao: Descrição do lote (opcional)
    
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
    c.setFont("Helvetica-Bold", 10)
    text_width = c.stringWidth(numero_lote, "Helvetica-Bold", 10)
    x_lote = margin_left + (usable_width - text_width) / 2
    y_lote = height - margin_top - 3.5 * mm
    c.drawString(x_lote, y_lote, numero_lote)
    
    # 2. DESCRIÇÃO (se houver, abaixo do número do lote, em fonte pequena)
    y_atual = y_lote - 3.5 * mm
    if descricao and descricao.strip():
        c.setFont("Helvetica", 5)
        # Quebrar descrição em múltiplas linhas se necessário
        max_width = usable_width - 1 * mm
        palavras = descricao.strip().split()
        linhas = []
        linha_atual = ""
        
        for palavra in palavras:
            teste_linha = linha_atual + (" " if linha_atual else "") + palavra
            if c.stringWidth(teste_linha, "Helvetica", 5) <= max_width:
                linha_atual = teste_linha
            else:
                if linha_atual:
                    linhas.append(linha_atual)
                linha_atual = palavra
        
        if linha_atual:
            linhas.append(linha_atual)
        
        # Limitar a 2 linhas para não ocupar muito espaço
        for i, linha in enumerate(linhas[:2]):
            c.drawString(margin_left, y_atual - (i * 2.5 * mm), linha)
        
        if len(linhas) > 2:
            # Indicar que há mais texto
            c.drawString(margin_left, y_atual - 5 * mm, "...")
        
        y_atual = y_atual - (len(linhas[:2]) * 2.5 * mm) - 1.5 * mm
    
    # 3. CAIXA (menor, alinhado à esquerda)
    if numero_caixa:
        c.setFont("Helvetica", 7)
        texto_caixa = f"Caixa:{numero_caixa}"
        c.drawString(margin_left, y_atual - 2.5 * mm, texto_caixa)
        y_atual = y_atual - 3.5 * mm
    
    # 4. DATA (menor, alinhado à esquerda)
    if data_criacao:
        c.setFont("Helvetica", 6)
        # Formatar data: MM/DD/YYYY HH:MM:SS AM/PM (formato da imagem)
        data_formatada = data_criacao.strftime("%m/%d/%Y %I:%M:%S %p")
        texto_data = f"Data: {data_formatada}"
        c.drawString(margin_left, y_atual - 2.5 * mm, texto_data)
        y_atual = y_atual - 3.5 * mm
    
    # 5. USUÁRIO (menor, alinhado à esquerda)
    if usuario_nome or usuario_email:
        c.setFont("Helvetica", 6)
        usuario_texto = usuario_email if usuario_email else (usuario_nome if usuario_nome else "")
        if usuario_texto:
            texto_usuario = f"Usuário: {usuario_texto}"
            c.drawString(margin_left, y_atual - 2.5 * mm, texto_usuario)
    
    # Finalizar PDF
    c.save()
    buffer.seek(0)
    
    return buffer

