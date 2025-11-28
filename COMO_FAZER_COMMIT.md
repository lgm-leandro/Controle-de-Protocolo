# 🚀 Como Fazer Commit - Passo a Passo

## 📋 Você já tem:
- ✅ GitHub Desktop instalado (computador e servidor)
- ✅ Código do sistema pronto
- ✅ Git já inicializado (já fizemos `git init`)

## 🎯 Passo a Passo Completo

### 1️⃣ Criar Repositório no GitHub

1. Acesse [github.com](https://github.com) e faça login
2. Clique no botão **"+"** (canto superior direito) → **"New repository"**
3. Preencha:
   - **Repository name**: `controle-protocolos` (ou outro nome de sua escolha)
   - **Description**: "Sistema de Gestão de Protocolos de Atendimento"
   - **Visibility**: 
     - ✅ **Private** (recomendado - só você vê)
     - ⚪ Public (qualquer um pode ver)
   - **⚠️ IMPORTANTE:**
     - ❌ **NÃO marque** "Add a README file"
     - ❌ **NÃO marque** "Add .gitignore" (já temos)
     - ❌ **NÃO marque** "Choose a license"
4. Clique em **"Create repository"**

### 2️⃣ Conectar Repositório Local ao GitHub (Seu Computador)

1. Abra o **GitHub Desktop**
2. No menu superior: **File** → **Add local repository**
3. Clique em **"Choose..."** e selecione a pasta:
   ```
   C:\Python\Controle de Protocolo
   ```
4. Clique em **"Add repository"**
5. Se pedir, faça login com sua conta do GitHub

### 3️⃣ Publicar no GitHub

1. No **GitHub Desktop**, você verá os arquivos na aba **"Changes"**
2. No campo **"Summary"** (parte inferior esquerda), digite:
   ```
   Configuração inicial do sistema de gestão de protocolos
   ```
3. (Opcional) Adicione descrição no campo **"Description"**
4. Clique em **"Commit to master"** (botão no canto inferior esquerdo)
5. Clique em **"Publish repository"** (botão no canto superior direito)
6. Deixe marcado **"Keep this code private"** (se quiser privado)
7. Clique em **"Publish repository"**

✅ **Pronto! Seu código está no GitHub!**

---

## 🔄 Como Fazer Commits Futuros

### No Seu Computador (Desenvolvimento):

#### 1. Fazer Mudanças no Código
- Editar arquivos
- Adicionar novos arquivos
- Modificar código existente

#### 2. Abrir GitHub Desktop
- Os arquivos modificados aparecerão na aba **"Changes"**

#### 3. Ver as Mudanças
- Clique em um arquivo para ver as diferenças (verde = adicionado, vermelho = removido)

#### 4. Adicionar Descrição
- No campo **"Summary"**, digite uma descrição clara:
  ```
  Adiciona geração de etiqueta PDF para lotes
  ```
  ou
  ```
  Corrige erro ao listar caixas
  ```

#### 5. Fazer Commit
- Clique em **"Commit to master"** (canto inferior esquerdo)

#### 6. Enviar para GitHub
- Clique em **"Push origin"** (canto superior direito)
  - Se não aparecer "Push origin", clique em **"Fetch origin"** primeiro

✅ **Mudanças enviadas para o GitHub!**

---

## 🖥️ No Servidor

### Clonar Repositório (Primeira Vez):

1. Abra o **GitHub Desktop** no servidor
2. No menu: **File** → **Clone repository**
3. Vá na aba **"GitHub.com"**
4. Selecione o repositório `controle-protocolos`
5. Escolha onde clonar (ex: `C:\Python\controle-protocolos`)
6. Clique em **"Clone"**

### Atualizar Código (Depois):

1. Abra o **GitHub Desktop** no servidor
2. Clique em **"Fetch origin"** (verificar atualizações)
3. Se houver atualizações, aparecerá **"Pull origin"**
4. Clique em **"Pull origin"** (baixar mudanças)
5. Parar o sistema (Ctrl+C se estiver rodando)
6. Reiniciar o sistema:
   ```powershell
   python run.py
   ```

---

## 📝 Exemplo Prático

### Cenário: Você acabou de adicionar a funcionalidade de etiqueta

#### No Seu Computador:

1. **Editei arquivos:**
   - `app/utils/etiquetas.py` (novo)
   - `app/routes/lotes.py` (modificado)
   - `app/templates/lotes/detalhes.html` (modificado)

2. **Abri GitHub Desktop**

3. **Vejo na aba "Changes":**
   ```
   Changes
   ├── app/utils/etiquetas.py (new file)
   ├── app/routes/lotes.py (modified)
   └── app/templates/lotes/detalhes.html (modified)
   ```

4. **Digitei no Summary:**
   ```
   Adiciona geração de etiqueta PDF para lotes
   ```

5. **Cliquei em "Commit to master"**

6. **Cliquei em "Push origin"**

✅ **Código enviado para GitHub!**

#### No Servidor:

1. **Abri GitHub Desktop**

2. **Cliquei em "Fetch origin"**

3. **Apareceu: "Pull origin" (1 commit behind)**

4. **Cliquei em "Pull origin"**

5. **Parar sistema:** Ctrl+C

6. **Reiniciar:**
   ```powershell
   python run.py
   ```

✅ **Sistema atualizado no servidor!**

---

## 🎯 Comandos Visuais do GitHub Desktop

### Barra Superior:
- **Fetch origin** → Verifica se há atualizações no GitHub
- **Pull origin** → Baixa atualizações do GitHub
- **Push origin** → Envia seus commits para o GitHub
- **Branch** → Seleciona ou cria branches

### Aba "Changes":
- Mostra arquivos modificados
- Clique no arquivo para ver diferenças
- Campo **Summary** → Descrição do commit
- Campo **Description** → Descrição detalhada (opcional)
- **Commit to master** → Faz o commit

### Aba "History":
- Mostra histórico de commits
- Clique em um commit para ver detalhes

---

## ⚠️ Dicas Importantes

### ✅ SEMPRE faça:

1. ✅ **Descreva bem o commit** no Summary
   - ❌ Ruim: "mudanças"
   - ✅ Bom: "Adiciona geração de etiqueta PDF"

2. ✅ **Commit antes de Push**
   - Primeiro: Commit
   - Depois: Push

3. ✅ **Push depois de Commit**
   - Sempre envie para GitHub

### ❌ NUNCA faça:

1. ❌ Commitar arquivos grandes desnecessários
2. ❌ Commitar o banco de dados (`database.db` já está no `.gitignore`)
3. ❌ Fazer Push sem Commit

---

## 🔐 Sobre o .gitignore

O arquivo `.gitignore` já está configurado para **NÃO** enviar:
- ✅ Banco de dados (`instance/database.db`)
- ✅ Arquivos temporários
- ✅ Ambiente virtual

**Isso significa que:**
- ✅ Código vai para GitHub
- ❌ Banco de dados **NÃO** vai para GitHub
- ✅ Cada computador mantém seu próprio banco

---

## 📋 Checklist Rápido

### Criar Repositório (Primeira Vez):
- [ ] Criar repositório no GitHub.com
- [ ] Abrir GitHub Desktop
- [ ] Adicionar repositório local
- [ ] Fazer primeiro commit
- [ ] Publicar no GitHub

### Fazer Mudanças (Depois):
- [ ] Editar código
- [ ] Abrir GitHub Desktop
- [ ] Ver mudanças
- [ ] Adicionar descrição
- [ ] Commit
- [ ] Push

### No Servidor:
- [ ] Clone (primeira vez)
- [ ] Pull (atualizações)

---

## 🆘 Problemas Comuns

### "Repository not found"
**Solução**: Verifique se está logado no GitHub Desktop com a conta correta.

### "Nothing to commit"
**Solução**: Não há mudanças para commitar. Continue trabalhando normalmente.

### "Can't push"
**Solução**: 
1. Faça `Fetch origin` primeiro
2. Se houver conflitos, resolva-os
3. Tente `Push` novamente

### "Permission denied"
**Solução**: Verifique se você tem permissão de escrita no repositório.

---

## ✅ Resumo

1. **Criar repositório** no GitHub.com
2. **Conectar** com GitHub Desktop
3. **Commit** suas mudanças
4. **Push** para o GitHub
5. **Pull** no servidor quando precisar

**Pronto! Agora você sabe como gerenciar seu código com Git!**

---

**Dúvidas? Consulte também:**
- `CONFIGURAR_GITHUB_DESKTOP.md` - Configuração inicial
- `GUIA_RAPIDO_GITHUB.md` - Comandos Git básicos

