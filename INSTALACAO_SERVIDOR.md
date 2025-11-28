# 🖥️ Instalação em Servidor Local - Acesso pela Rede

## 📍 Arquitetura

Quando você instala o sistema em um **servidor local**:

```
┌─────────────────┐
│  SERVIDOR       │
│  (192.168.1.10) │
│                 │
│  ✅ Sistema     │
│  ✅ Banco DB    │ ← Todos acessam este mesmo banco
│                 │
└─────────────────┘
        ▲
        │
        │ (Rede Local)
        │
    ┌───┴───┬─────────┬──────────┐
    │       │         │          │
┌───┴──┐ ┌─┴───┐  ┌──┴──┐   ┌───┴──┐
│ PC 1 │ │ PC 2│  │ PC 3│   │ PC 4 │
└──────┘ └─────┘  └─────┘   └──────┘
```

**Todos os computadores acessam o mesmo sistema e o mesmo banco de dados!**

## ✅ Sobre o Banco de Dados

**A resposta à sua pergunta:**

❓ "Caso for alterado algo no banco, não será replicado no servidor?"

✅ **Resposta: SIM, será replicado!** 

- Quando você acessa o sistema pelo navegador, **todas as alterações** são feitas **direto no banco do servidor**
- Não há problema de replicação
- Todos os usuários veem as mesmas informações
- Mudanças são imediatas para todos

## 🔧 Como Funciona

### No Servidor:
- O sistema roda no servidor
- O banco de dados (`instance/database.db`) fica no servidor
- Todos os acessos (PC 1, PC 2, PC 3...) vão para o mesmo servidor
- Todas as mudanças ficam no banco do servidor

### Nos Computadores da Rede:
- Apenas acessam via navegador (ex: `http://192.168.1.10:8000`)
- Não instalam nada localmente
- Não têm banco de dados local
- Tudo roda no servidor

## 📋 Passo a Passo - Instalação no Servidor

### 1. Preparar o Servidor

**No servidor, instale:**
- Python 3.10 ou superior
- Git (para atualizar o código)

### 2. Clonar o Repositório no Servidor

```powershell
# No servidor
cd C:\Python
git clone https://github.com/SEU_USUARIO/controle-protocolos.git
cd controle-protocolos

# Instalar dependências
pip install -r requirements.txt
```

### 3. Configurar Acesso pela Rede

**Opção A: Usar o IP do servidor**

1. Descobrir o IP do servidor:
```powershell
ipconfig
# Procure por "IPv4 Address" (ex: 192.168.1.10)
```

2. Modificar `run.py` para aceitar conexões externas:

```python
uvicorn.run(
    "app.main:app",
    host="0.0.0.0",  # Aceita conexões de qualquer IP
    port=8000,
    reload=True
)
```

3. No firewall do Windows, liberar a porta 8000:
```powershell
# Abrir PowerShell como Administrador
New-NetFirewallRule -DisplayName "Controle Protocolos" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
```

### 4. Iniciar o Sistema no Servidor

```powershell
python run.py
```

### 5. Acessar de Outros Computadores

Nos outros PCs da rede, acesse no navegador:

```
http://IP_DO_SERVIDOR:8000
```

Exemplo: `http://192.168.1.10:8000`

## 🔄 Atualizar o Sistema (Deploy)

### No Computador de Desenvolvimento (seu PC):

```powershell
# Fazer mudanças no código
# ...

# Commitar mudanças
git add .
git commit -m "Descrição das mudanças"
git push
```

### No Servidor:

```powershell
# Entrar na pasta do sistema
cd C:\Python\controle-protocolos

# Parar o sistema (Ctrl+C se estiver rodando)

# Baixar atualizações
git pull

# Reiniciar o sistema
python run.py
```

## ⚠️ Importante - Sobre o Banco de Dados

### ✅ O que o Git faz:
- Atualiza apenas o **código** (arquivos .py, templates, etc.)
- **NÃO atualiza** o banco de dados

### ✅ O que acontece com o banco:
- O banco fica no servidor: `instance/database.db`
- Mudanças no banco são feitas quando os usuários usam o sistema
- Não precisa "replicar" nada - tudo já está no servidor
- Todos os usuários acessam o mesmo banco

### 🔄 Se precisar migrar esquema do banco:
- As migrações rodam automaticamente na inicialização
- O código já tem migrações configuradas
- Ao atualizar o código via Git, as migrações rodam na próxima inicialização

## 🛡️ Boas Práticas

### 1. Backup do Banco de Dados

Configure backup automático do `instance/database.db`:

```powershell
# Script de backup (pode agendar no Agendador de Tarefas do Windows)
Copy-Item "C:\Python\controle-protocolos\instance\database.db" "C:\Backups\database_$(Get-Date -Format 'yyyyMMdd_HHmmss').db"
```

### 2. Atualizações Seguras

Sempre faça backup antes de atualizar:

```powershell
# 1. Fazer backup do banco
Copy-Item instance\database.db instance\database_backup.db

# 2. Parar o sistema
# (Ctrl+C)

# 3. Atualizar código
git pull

# 4. Testar se funciona
python run.py

# 5. Se der erro, restaurar backup
# Copy-Item instance\database_backup.db instance\database.db
```

### 3. Executar como Serviço (Opcional)

Para o sistema rodar automaticamente ao ligar o servidor:

**Usando NSSM (Non-Sucking Service Manager):**
1. Baixe: https://nssm.cc/download
2. Instale o sistema como serviço do Windows

## 📊 Resumo

### ✅ SIM - Será Replicado no Servidor:
- ✅ Mudanças no banco feitas pelos usuários
- ✅ Dados cadastrados
- ✅ Protocolos, lotes, caixas criados
- ✅ Todas as operações normais do sistema

### ❌ NÃO - Não precisa replicar:
- ❌ Código do sistema (atualizado via Git)
- ❌ Mudanças no código (já são via Git)

## 🎯 Resposta Direta

**"Caso for alterado algo no banco, não será replicado no servidor?"**

**Resposta:** 
- ✅ **SIM, será replicado automaticamente!**
- Quando um usuário faz qualquer alteração (cadastra protocolo, cria lote, etc.), isso é feito **direto no banco do servidor**
- Não precisa fazer nada manual
- Todos veem as mudanças imediatamente

**Git serve apenas para atualizar o código**, não o banco de dados. O banco vive no servidor e é acessado por todos os usuários.

---

**💡 Dica:** Configure backup automático do banco de dados para segurança!

