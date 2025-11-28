// JavaScript principal
document.addEventListener('DOMContentLoaded', function() {
    // Auto-focus em campos de busca
    const searchInputs = document.querySelectorAll('input[type="search"], input[name="busca"]');
    if (searchInputs.length > 0) {
        searchInputs[0].focus();
    }
    
    // Confirmação para ações destrutivas
    const deleteButtons = document.querySelectorAll('.btn-danger, [data-confirm]');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm') || 'Tem certeza que deseja realizar esta ação?';
            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
    });
    
    // Auto-submit em campos de busca após digitar
    let searchTimeout;
    const searchFields = document.querySelectorAll('input[type="search"]');
    searchFields.forEach(field => {
        field.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            const form = this.closest('form');
            if (form) {
                searchTimeout = setTimeout(() => {
                    form.submit();
                }, 500);
            }
        });
    });
});

// Função para buscar protocolo por código de barras
async function buscarProtocolo(codigoBarras) {
    try {
        const response = await fetch(`/protocolos/buscar/${codigoBarras}`);
        const data = await response.json();
        
        if (response.ok) {
            return data;
        } else {
            throw new Error(data.error || 'Protocolo não encontrado');
        }
    } catch (error) {
        console.error('Erro ao buscar protocolo:', error);
        throw error;
    }
}

// Função para ler código de barras via webcam (requer configuração adicional)
function iniciarLeituraWebcam() {
    // TODO: Implementar leitura via webcam usando pyzbar ou biblioteca JavaScript
    alert('Funcionalidade de leitura por webcam será implementada em breve.');
}

