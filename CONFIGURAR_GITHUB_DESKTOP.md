# 🚀 Configurar GitHub Desktop - Computador e Servidor

## 📋 Pré-requisitos

- ✅ GitHub Desktop instalado no seu computador
- ✅ GitHub Desktop instalado no servidor
- ✅ Conta no GitHub (ou criar uma)

## 🎯 Passo a Passo Completo

### 1️⃣ No Seu Computador (Desenvolvimento)

#### A. Criar Repositório no GitHub

1. Acesse [github.com](https://github.com) e faça login
2. Clique no botão **"+"** (canto superior direito) → **"New repository"**
3. Preencha:
   - **Repository name**: `controle-protocolos` (ou outro nome)
   - **Description**: "Sistema de Gestão de Faturamento"
   - **Visibility**: Private (recomendado) ou Public
   - **NÃO marque** "Add a README file" (já temos)
   - **NÃO marque** "Add .gitignore" (já temos)
4. Clique em **"Create repository"**

#### B. Conectar Repositório Local ao GitHub

1. Abra o **GitHub Desktop**
2. No menu: **File** → **Add local repository**
3. Clique em **"Choose..."** e selecione a pasta:
   ```
   C:\Python\Controle de Protocolo
   ```
4. Clique em **"Add repository"**

#### C. Publicar no GitHub

1. No GitHub Desktop, você verá os arquivos não commitados
2. No campo **"Summary"** (parte inferior), digite:
   ```
   Configuração inicial do sistema
   ```
3. Clique em **"Commit to master"** (ou "Commit to main")
4. Clique em **"Publish repository"** (botão no topo)
5. Selecione o repositório que você criou no GitHub
6. Clique em **"Publish repository"**

✅ **Pronto! Seu código está no GitHub!**

---

### 2️⃣ No Servidor

#### A. Clonar Repositório do GitHub

1. Abra o **GitHub Desktop** no servidor
2. No menu: **File** → **Clone repository**
3. Vá na aba **"GitHub.com"**
4. Selecione o repositório `controle-protocolos`
5. Escolha onde clonar (ex: `C:\Python\controle-protocolos`)
6. Clique em **"Clone"**

#### B. Instalar Dependências

1. Abra o PowerShell no servidor
2. Navegue até a pasta:
   ```powershell
   cd C:\Python\controle-protocolos
   ```
3. Instale as dependências:
   ```powershell
   pip install -r requirements.txt
   ```

#### C. Configurar Banco de Dados

O banco será criado automaticamente na primeira execução.

---

## 🔄 Workflow de Desenvolvimento

### No Seu Computador (Fazer Mudanças):

1. **Fazer alterações** no código
2. **Abrir GitHub Desktop**
3. **Ver mudanças** na aba "Changes"
4. **Adicionar descrição** no campo "Summary"
5. **Clicar em "Commit to master"**
6. **Clicar em "Push origin"** (enviar para GitHub)

### No Servidor (Atualizar):

1. **Abrir GitHub Desktop** no servidor
2. **Clicar em "Fetch origin"** (verificar atualizações)
3. Se houver atualizações, aparecerá **"Pull origin"**
4. **Clicar em "Pull origin"** (baixar mudanças)
5. **Parar o sistema** (Ctrl+C se estiver rodando)
6. **Reiniciar o sistema**:
   ```powershell
   python run.py
   ```

---

## 📝 Exemplo Prático

### Cenário: Adicionar nova funcionalidade

#### No Seu Computador:

1. Editar arquivo `app/routes/lotes.py`
2. Abrir GitHub Desktop
3. Ver mudanças:
   ```
   Changes
   └── app/routes/lotes.py (modified)
   ```
4. Digitar: `"Adiciona geração de etiqueta PDF"`
5. Clicar em **"Commit to master"**
6. Clicar em **"Push origin"**

#### No Servidor:

1. Abrir GitHub Desktop
2. Clicar em **"Fetch origin"**
3. Verá: **"Pull origin"** (1 commit behind)
4. Clicar em **"Pull origin"**
5. Parar sistema (Ctrl+C)
6. Reiniciar:
   ```powershell
   python run.py
   ```

✅ **Sistema atualizado no servidor!**

---

## 🔐 Configurações Importantes

### .gitignore (Já Configurado)

O arquivo `.gitignore` já está configurado para **NÃO** enviar:
- ✅ Banco de dados (`instance/database.db`)
- ✅ Arquivos temporários
- ✅ Ambiente virtual

**Isso significa:**
- ✅ Código vai para GitHub
- ❌ Banco de dados NÃO vai para GitHub
- ✅ Cada computador mantém seu próprio banco

### Banco de Dados

- **Seu computador**: `C:\Python\Controle de Protocolo\instance\database.db`
- **Servidor**: `C:\Python\controle-protocolos\instance\database.db`

**São bancos separados!** Dados não são sincronizados via Git.

---

## 🎯 Comandos Úteis do GitHub Desktop

### No Seu Computador:

| Ação | Como Fazer |
|------|------------|
| Ver mudanças | Abrir GitHub Desktop → aba "Changes" |
| Commitar | Digitar descrição → "Commit to master" |
| Enviar para GitHub | "Push origin" |
| Ver histórico | Aba "History" |

### No Servidor:

| Ação | Como Fazer |
|------|------------|
| Verificar atualizações | "Fetch origin" |
| Baixar mudanças | "Pull origin" |
| Ver histórico | Aba "History" |

---

## ⚠️ Dicas Importantes

### ✅ SEMPRE faça:

1. ✅ **Commit** antes de fazer `Push`
2. ✅ **Pull** no servidor antes de reiniciar
3. ✅ **Backup** do banco antes de atualizar no servidor
4. ✅ **Testar** localmente antes de enviar

### ❌ NUNCA faça:

1. ❌ Commitar o banco de dados
2. ❌ Fazer `Pull` com o sistema rodando
3. ❌ Editar código diretamente no servidor (sempre no seu PC)

---

## 🔄 Fluxo Completo Visual

```
SEU COMPUTADOR              GITHUB              SERVIDOR
      │                       │                     │
      │─ Editar código ──────>│                     │
      │                       │                     │
      │─ Commit ─────────────>│                     │
      │                       │                     │
      │─ Push ────────────────>│                     │
      │                       │                     │
      │                       │<─── Fetch/Pull ─────│
      │                       │                     │
      │                       │   (reinicia sistema)│
      │                       │                     │
      │                       │   ✅ Atualizado!     │
```

---

## 🆘 Resolução de Problemas

### Erro: "Repository not found"

**Solução**: Verifique se você está logado no GitHub Desktop com a conta correta.

### Erro: "Permission denied"

**Solução**: Verifique se você tem permissão de escrita no repositório.

### Erro: "Merge conflict"

**Solução**: 
1. No GitHub Desktop, clique em "Repository" → "Open in Command Prompt"
2. Execute: `git pull origin master`
3. Resolva os conflitos manualmente
4. Faça commit novamente

### Erro: "Can't push"

**Solução**: 
1. Faça `Pull` primeiro
2. Resolva conflitos se houver
3. Tente `Push` novamente

---

## ✅ Checklist de Configuração

### No Seu Computador:

- [ ] Repositório criado no GitHub
- [ ] GitHub Desktop conectado ao repositório local
- [ ] Primeiro commit feito
- [ ] Código publicado no GitHub

### No Servidor:

- [ ] Repositório clonado do GitHub
- [ ] Dependências instaladas (`pip install -r requirements.txt`)
- [ ] Sistema testado (`python run.py`)
- [ ] Tudo funcionando

---

## 🎉 Pronto!

Agora você pode:
- ✅ Desenvolver no seu computador
- ✅ Enviar mudanças para GitHub
- ✅ Atualizar o servidor facilmente
- ✅ Manter histórico de todas as mudanças

**Dúvidas? Consulte os outros guias:**
- `GUIA_RAPIDO_GITHUB.md` - Comandos Git básicos
- `DESENVOLVIMENTO_SERVIDOR.md` - Workflow detalhado


