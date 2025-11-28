# Como Copiar o Sistema para Outro Computador

## 🎯 Recomendação: Usar GitHub (Melhor Opção)

O GitHub é a melhor opção para copiar e manter o sistema sincronizado entre computadores. Ele oferece:
- ✅ Controle de versão
- ✅ Backup automático
- ✅ Fácil compartilhamento
- ✅ Histórico de mudanças
- ✅ Colaboração em equipe

## 📋 Passo a Passo - Usando GitHub

### 1. Preparar o Repositório Local

No computador atual, execute os seguintes comandos no PowerShell (na pasta do projeto):

```powershell
# Inicializar o repositório Git
git init

# Adicionar todos os arquivos
git add .

# Fazer o primeiro commit
git commit -m "Versão inicial do sistema de controle de protocolos"
```

### 2. Criar Repositório no GitHub

1. Acesse https://github.com e faça login (ou crie uma conta se não tiver)
2. Clique no botão **"+"** no canto superior direito e selecione **"New repository"**
3. Dê um nome ao repositório (ex: `controle-protocolos`)
4. **NÃO marque** "Initialize this repository with a README"
5. Clique em **"Create repository"**

### 3. Conectar e Enviar para o GitHub

No PowerShell, execute (substitua `SEU_USUARIO` e `NOME_DO_REPOSITORIO`):

```powershell
# Adicionar o repositório remoto do GitHub
git remote add origin https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git

# Enviar código para o GitHub
git branch -M main
git push -u origin main
```

Se pedir autenticação, você pode:
- Usar um **Personal Access Token** (GitHub → Settings → Developer settings → Personal access tokens)
- Ou usar **GitHub Desktop** (interface gráfica mais fácil)

### 4. Baixar em Outro Computador

No outro computador:

```powershell
# Clonar o repositório
git clone https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git

# Entrar na pasta
cd NOME_DO_REPOSITORIO

# Instalar dependências
pip install -r requirements.txt

# Executar migrações e iniciar
python run.py
```

## 🔄 Atualizar o Sistema (Depois de Fazer Mudanças)

### No Computador Original:

```powershell
# Ver o que mudou
git status

# Adicionar mudanças
git add .

# Salvar mudanças
git commit -m "Descrição das mudanças"

# Enviar para o GitHub
git push
```

### No Outro Computador:

```powershell
# Baixar atualizações
git pull
```

## 📦 Opção Alternativa: Copiar Manualmente

Se preferir não usar GitHub, você pode copiar manualmente:

### Arquivos e Pastas para Copiar:

✅ **Copiar TUDO exceto:**
- `__pycache__/` (pasta de cache do Python)
- `instance/database.db` (banco de dados - será criado automaticamente)
- `venv/` ou `env/` (ambiente virtual - criar novo)
- `.git/` (se usar Git)

### Passo a Passo Manual:

1. **Copiar arquivos** para o outro computador (pendrive, rede, etc.)
2. **Instalar Python** (versão 3.10 ou superior)
3. **Instalar dependências:**
   ```powershell
   pip install -r requirements.txt
   ```
4. **Executar o sistema:**
   ```powershell
   python run.py
   ```

O banco de dados será criado automaticamente na primeira execução.

## ⚙️ Configurações Importantes

### Arquivos que NÃO devem ser compartilhados:

- `instance/database.db` - banco de dados (já está no .gitignore)
- `.env` - variáveis de ambiente locais (já está no .gitignore)
- Arquivos na pasta `uploads/` - arquivos enviados pelos usuários

### O que o .gitignore já protege:

O arquivo `.gitignore` já está configurado para **NÃO** enviar:
- Banco de dados (`database.db`)
- Cache do Python (`__pycache__`)
- Ambiente virtual (`venv/`)
- Arquivos de upload (`uploads/*`)

## 🔐 Segurança

⚠️ **IMPORTANTE:**
- O arquivo `config.py` pode conter informações sensíveis
- Verifique antes de fazer commit no GitHub
- Considere usar variáveis de ambiente (`.env`) para senhas e chaves secretas

## 📚 Recursos Adicionais

### GitHub Desktop (Interface Gráfica):

Se preferir uma interface gráfica em vez da linha de comando:
1. Baixe: https://desktop.github.com/
2. Faça login com sua conta GitHub
3. Clique em "File" → "Clone Repository"
4. Selecione seu repositório e clone

### Tutorial Visual do GitHub:

- Guia oficial: https://docs.github.com/pt/get-started/quickstart

## 🆘 Problemas Comuns

### Erro: "git não é reconhecido"
**Solução:** Instale o Git: https://git-scm.com/download/win

### Erro ao fazer push (autenticação)
**Solução:** Use Personal Access Token ou GitHub Desktop

### O sistema não inicia no outro computador
**Solução:** 
1. Verifique se o Python está instalado: `python --version`
2. Instale as dependências: `pip install -r requirements.txt`
3. Verifique se a porta 8000 está livre

## 📝 Checklist para Copiar

- [ ] Criar repositório no GitHub (ou preparar pendrive/rede)
- [ ] Fazer commit inicial do código
- [ ] Copiar para outro computador (clone ou manual)
- [ ] Instalar Python 3.10+
- [ ] Instalar dependências (`pip install -r requirements.txt`)
- [ ] Executar o sistema (`python run.py`)
- [ ] Testar login (admin / admin123)
- [ ] **Decidir sobre banco de dados:**
  - [ ] Criar novo banco vazio (padrão - cada computador terá dados diferentes)
  - [ ] OU copiar `instance/database.db` do computador original (para ter os mesmos dados)

## 🗄️ Sobre o Banco de Dados

⚠️ **IMPORTANTE:** Por padrão, cada computador terá seu **próprio banco de dados independente**.

- ✅ O banco será criado automaticamente na pasta `instance/database.db`
- ✅ Cada computador terá dados separados (não compartilhados)
- ✅ Se quiser os mesmos dados, copie o arquivo `database.db` manualmente

**Veja mais detalhes em:** `BANCO_DE_DADOS.md`

---

**💡 Dica:** Use GitHub para ter backup automático e poder acessar de qualquer lugar!

