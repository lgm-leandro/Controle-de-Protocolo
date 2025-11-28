# 🗄️ Como Funciona o Banco de Dados

## 📍 Localização do Banco de Dados

O sistema usa **SQLite**, que é um banco de dados em **arquivo único**:

```
📁 Controle de Protocolo/
  └── 📁 instance/
      └── 📄 database.db  ← Este é o banco de dados
```

## ⚙️ Como Funciona em Cada Computador

### Situação Atual (Padrão)

**Cada computador terá seu próprio banco de dados independente:**

- ✅ **Computador 1**: `C:\Python\Controle de Protocolo\instance\database.db`
- ✅ **Computador 2**: `C:\Python\Controle de Protocolo\instance\database.db`

**⚠️ IMPORTANTE:** 
- Os dados **NÃO são compartilhados** automaticamente
- Cada computador terá dados diferentes
- São bancos de dados separados

## 🔄 Opções para Compartilhar Dados

### Opção 1: Banco de Dados Local (Atual) ⭐ Recomendado para uso individual

**Como funciona:**
- Cada computador tem seu próprio banco
- Dados não são sincronizados
- Ideal para uso individual em cada máquina

**Vantagens:**
- ✅ Funciona offline
- ✅ Mais rápido
- ✅ Não precisa de servidor

**Desvantagens:**
- ❌ Dados não são compartilhados
- ❌ Mudanças em um computador não aparecem no outro

### Opção 2: Copiar o Banco de Dados Manualmente

Se quiser copiar os dados de um computador para outro:

**No computador original:**
```powershell
# Parar o sistema primeiro (Ctrl+C)
# Copiar o arquivo database.db
```

**No outro computador:**
```powershell
# Colocar o arquivo em: instance/database.db
# Substituir o arquivo vazio pelo copiado
```

⚠️ **CUIDADO:** 
- Faça backup antes de copiar
- O arquivo pode ficar grande
- Não copie enquanto o sistema está rodando

### Opção 3: Banco de Dados Compartilhado (PostgreSQL/MySQL)

Para **múltiplos computadores acessarem os mesmos dados**:

**Como configurar:**

1. **Instalar PostgreSQL** em um servidor (ou computador principal)

2. **Alterar `config.py`:**
```python
# Antes (SQLite - local):
DATABASE_URL: str = "sqlite:///./instance/database.db"

# Depois (PostgreSQL - compartilhado):
DATABASE_URL: str = "postgresql://usuario:senha@IP_DO_SERVIDOR:5432/nome_banco"
```

3. **Instalar driver PostgreSQL:**
```powershell
pip install psycopg2-binary
```

4. **Todos os computadores acessam o mesmo banco**

**Vantagens:**
- ✅ Dados sincronizados em tempo real
- ✅ Todos veem as mesmas informações
- ✅ Ideal para equipe trabalhando junto

**Desvantagens:**
- ❌ Precisa de servidor de banco de dados
- ❌ Precisa de rede/internet
- ❌ Configuração mais complexa

## 📋 Situações de Uso

### Se você trabalha sozinho em computadores diferentes:

**Use SQLite (padrão atual)** - Cada computador tem seu próprio banco

### Se você tem uma equipe trabalhando junto:

**Use PostgreSQL** - Todos acessam o mesmo banco compartilhado

### Se quer copiar dados entre computadores:

**Copie manualmente o arquivo `database.db`** quando necessário

## 🔧 Configuração Atual

O sistema está configurado para usar **SQLite local**:

```python
# config.py
DATABASE_URL: str = "sqlite:///./instance/database.db"
```

Isso significa:
- ✅ Banco criado automaticamente na pasta `instance/`
- ✅ Funciona em qualquer computador
- ✅ Não precisa instalar nada adicional
- ✅ Cada computador tem seu próprio banco

## 📝 Checklist para Copiar Sistema

Quando copiar o sistema para outro computador:

- [ ] **Código do sistema** → Copia via GitHub/clone
- [ ] **Banco de dados** → Escolha:
  - [ ] Criar novo banco vazio (padrão)
  - [ ] OU copiar `instance/database.db` do computador original
- [ ] **Dados importados** → Se copiou o banco, os dados já vêm junto

## 💡 Recomendação

**Para começar:**
1. Use SQLite (padrão) - cada computador com seu próprio banco
2. Se precisar copiar dados, exporte via Excel e importe no outro computador
3. Ou copie manualmente o arquivo `database.db`

**Para produção/equipe:**
1. Migre para PostgreSQL em servidor centralizado
2. Todos os computadores acessam o mesmo banco

---

**Resumo:** Cada computador terá seu próprio banco de dados por padrão. Para compartilhar, você pode copiar o arquivo `database.db` ou migrar para PostgreSQL.

