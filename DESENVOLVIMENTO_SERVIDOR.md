# 💻 Desenvolvimento Local + Servidor em Produção

## 🎯 Arquitetura

```
┌─────────────────────────────────┐
│  SEU COMPUTADOR (Desenvolvimento)│
│                                  │
│  ✅ Código local                 │
│  ✅ Git para versionamento       │
│  ✅ Faz alterações               │
│  ❌ SEM banco de dados local     │
│                                  │
│  → git commit                    │
│  → git push                      │
└──────────┬───────────────────────┘
           │
           │ (GitHub)
           │
┌──────────▼───────────────────────┐
│  SERVIDOR (Produção)             │
│                                  │
│  ✅ Código do sistema            │
│  ✅ Banco de dados (database.db) │
│  ✅ Sistema rodando              │
│                                  │
│  ← git pull                      │
└──────────────────────────────────┘
```

## ✅ É POSSÍVEL! Veja Como:

### Workflow Completo

#### 1️⃣ No Seu Computador (Desenvolvimento)

```powershell
# Fazer alterações no código
# Editar arquivos .py, templates, etc.

# Ver o que mudou
git status

# Adicionar mudanças
git add .

# Commitar
git commit -m "Descrição das alterações"

# Enviar para o GitHub
git push
```

#### 2️⃣ No Servidor (Produção)

```powershell
# Parar o sistema (Ctrl+C se estiver rodando)

# Atualizar código do GitHub
git pull

# Reiniciar o sistema
python run.py
```

## 🔧 Configuração Recomendada

### No Seu Computador de Desenvolvimento:

**Opção A: Apenas desenvolvimento (sem banco local)**

```powershell
# Clonar repositório
git clone https://github.com/SEU_USUARIO/controle-protocolos.git
cd controle-protocolos

# Instalar dependências
pip install -r requirements.txt

# NÃO precisa rodar o sistema aqui
# Apenas editar código e fazer commits
```

**Opção B: Testar localmente também**

Se quiser testar as mudanças antes de enviar para o servidor:

```powershell
# Clonar repositório
git clone https://github.com/SEU_USUARIO/controle-protocolos.git
cd controle-protocolos

# Instalar dependências
pip install -r requirements.txt

# Rodar localmente para testar (opcional)
python run.py
# Acessa em: http://localhost:8000
# Banco será criado em: instance/database.db (local)
```

**⚠️ Importante:** 
- O banco local é separado do servidor
- Use apenas para testes
- Para produção, sempre atualize o servidor

## 📋 Passo a Passo Detalhado

### Cenário: Você quer adicionar uma nova funcionalidade

#### 1. No seu computador:

```powershell
# 1. Fazer alterações no código
# Editar arquivos necessários

# 2. Testar localmente (opcional)
python run.py
# Testar no navegador: http://localhost:8000

# 3. Se tudo ok, commitar
git add .
git commit -m "Adiciona nova funcionalidade X"

# 4. Enviar para GitHub
git push
```

#### 2. No servidor:

```powershell
# 1. Parar o sistema
# Pressionar Ctrl+C no terminal onde está rodando

# 2. Fazer backup do banco (RECOMENDADO)
Copy-Item instance\database.db instance\database_backup_$(Get-Date -Format 'yyyyMMdd_HHmmss').db

# 3. Atualizar código
cd C:\Python\controle-protocolos
git pull

# 4. Verificar se há mudanças no banco (migrações)
# As migrações rodam automaticamente na inicialização

# 5. Reiniciar o sistema
python run.py
```

## 🗄️ Sobre o Banco de Dados

### ✅ O que acontece:

1. **Banco fica no servidor**: `instance/database.db`
2. **Git não toca no banco**: O `.gitignore` já está configurado
3. **Dados permanecem**: Ao fazer `git pull`, o banco não é alterado
4. **Migrações automáticas**: Se você mudou o schema, as migrações rodam automaticamente

### 🔄 Migrações de Schema com Alembic

O sistema usa **Alembic** para versionar mudanças no banco de dados via Git!

**Se você alterar os modelos (`app/models.py`):**

```python
# Exemplo: Adicionar nova coluna
class Protocolo(Base):
    # ...
    nova_coluna = Column(String(100))  # Nova coluna
```

**Workflow completo:**

1. Alterar `app/models.py`
2. Criar migração: `python scripts/create_migration.py "Adiciona nova coluna"`
3. Revisar arquivo gerado em `alembic/versions/`
4. Commitar: `git add alembic/versions/ app/models.py && git commit && git push`
5. No servidor: `git pull`
6. Ao iniciar, migrações aplicam automaticamente
7. Pronto! Código e banco atualizados

**⚠️ IMPORTANTE:**
- ✅ Migrações são versionadas no Git (pasta `alembic/versions/`)
- ✅ Faça backup antes de atualizar
- ✅ Teste as migrações localmente primeiro
- ✅ Revise sempre a migração gerada antes de commitar

**Veja `GUIA_ALEMBIC.md` para mais detalhes!**

## 🔐 Boas Práticas

### 1. Sempre faça backup antes de atualizar o servidor

```powershell
# Script de backup automático
Copy-Item instance\database.db instance\backups\database_$(Get-Date -Format 'yyyyMMdd_HHmmss').db
```

### 2. Teste localmente antes de enviar para produção

```powershell
# No seu computador
python run.py
# Testar todas as funcionalidades
# Se tudo ok, então commitar e enviar
```

### 3. Use branches para mudanças grandes

```powershell
# Criar branch para nova funcionalidade
git checkout -b nova-funcionalidade

# Fazer alterações
# ...

# Testar
# ...

# Se tudo ok, mesclar
git checkout main
git merge nova-funcionalidade
git push
```

### 4. Versionamento do banco de dados

**NÃO versionar o banco:**
- ✅ O `.gitignore` já protege `instance/database.db`
- ✅ Não commita o banco de dados

**Para backup do banco:**
- Use script de backup separado
- Ou exporte dados via Excel quando necessário

## 🚀 Workflow Completo de Desenvolvimento

### Fluxo Normal:

```
1. Desenvolver no seu PC
   ↓
2. Testar localmente (opcional)
   ↓
3. git add . && git commit -m "..." && git push
   ↓
4. No servidor: git pull
   ↓
5. No servidor: python run.py (reiniciar)
   ↓
6. Pronto! Sistema atualizado
```

### Fluxo com Mudanças no Banco (Alembic):

```
1. Desenvolver mudanças nos modelos (app/models.py)
   ↓
2. Criar migração: python scripts/create_migration.py "descrição"
   ↓
3. Revisar migração gerada em alembic/versions/
   ↓
4. Testar localmente: python scripts/migrate.py
   ↓
5. git add alembic/versions/ app/models.py && git commit && git push
   ↓
6. No servidor: BACKUP do banco
   ↓
7. No servidor: git pull
   ↓
8. No servidor: python run.py (migrações aplicam automaticamente)
   ↓
9. Verificar se tudo funcionou
   ↓
10. Pronto! Sistema e banco atualizados
```

## ⚠️ Cuidados Importantes

### ❌ NÃO fazer:

- ❌ Commitar o arquivo `database.db`
- ❌ Fazer `git pull` com o sistema rodando
- ❌ Atualizar o servidor sem backup
- ❌ Alterar o banco diretamente no servidor (use o sistema)

### ✅ SEMPRE fazer:

- ✅ Backup antes de atualizar o servidor
- ✅ Testar mudanças localmente primeiro
- ✅ Parar o sistema antes de `git pull`
- ✅ Verificar se tudo funcionou após atualizar

## 📝 Exemplo Prático

### Cenário: Adicionar um campo novo na tabela de protocolos

**No seu computador:**

```python
# app/models.py
class Protocolo(Base):
    # ... campos existentes ...
    prioridade = Column(String(20))  # NOVO CAMPO
```

```powershell
# Commitar mudança
git add app/models.py
git commit -m "Adiciona campo prioridade aos protocolos"
git push
```

**No servidor:**

```powershell
# 1. Backup
Copy-Item instance\database.db instance\backup_antes_prioridade.db

# 2. Parar sistema
# Ctrl+C

# 3. Atualizar
git pull

# 4. Reiniciar (migração roda automaticamente)
python run.py
```

**Resultado:**
- ✅ Código atualizado
- ✅ Banco atualizado (nova coluna adicionada)
- ✅ Dados existentes preservados
- ✅ Sistema funcionando

## 🎯 Resumo

### ✅ SIM, você pode:

- ✅ Fazer alterações no código no seu computador
- ✅ Usar Git para versionar
- ✅ Atualizar o servidor via `git pull`
- ✅ O banco permanece no servidor
- ✅ Dados não são perdidos

### 🔄 Como funciona:

1. **Desenvolver** → Seu computador
2. **Versionar** → GitHub (via Git)
3. **Produção** → Servidor (via git pull)
4. **Banco** → Sempre no servidor (não é versionado)

### 💡 Dica:

Use dois terminais:
- **Terminal 1 (servidor)**: Monitorar o sistema rodando
- **Terminal 2 (servidor)**: Fazer `git pull` quando necessário

---

**✅ Pronto! Você pode desenvolver no seu computador e atualizar o servidor facilmente via Git!**

