# 🔍 Como Funcionam as Migrações do Alembic

## ❓ Pergunta: Migrações contêm dados?

### ❌ **NÃO!** Migrações são apenas **SCRIPTS de estrutura**

As migrações do Alembic **NÃO contêm dados** do banco. Elas são apenas **instruções** de como alterar a **estrutura** (schema) do banco.

## 📋 O que são migrações?

Migrações são **scripts Python** que descrevem mudanças no schema:

### Exemplo de Migração:

```python
# alembic/versions/abc123_adiciona_campo.py
def upgrade() -> None:
    op.add_column('protocolos', sa.Column('prioridade', sa.String(20), nullable=True))

def downgrade() -> None:
    op.drop_column('protocolos', 'prioridade')
```

**O que isso faz:**
- ✅ Adiciona uma **coluna** na tabela
- ✅ Não mexe nos **dados** existentes
- ✅ Dados permanecem intactos

## 🎯 Como Funciona na Prática

### No Seu Computador:

```
1. Você cria uma migração
   → Arquivo Python com instruções de mudança
   → NÃO contém dados do banco

2. Você commita no Git
   → Apenas o arquivo de migração
   → Zero dados do banco
```

### No Servidor:

```
1. Você faz git pull
   → Recebe o arquivo de migração
   → NÃO recebe dados

2. Sistema aplica a migração
   → Lê o script de migração
   → Altera a ESTRUTURA do banco do servidor
   → Dados do servidor permanecem intactos
```

## 📊 Comparação Visual

### ❌ O que NÃO é:

```
Migração ≠ Backup do Banco
Migração ≠ Dados do Banco
Migração ≠ Dump SQL
```

### ✅ O que é:

```
Migração = Instruções de mudança
Migração = "Adiciona coluna X"
Migração = "Remove tabela Y"
Migração = "Altera tipo de coluna Z"
```

## 🔄 Fluxo Completo

### Cenário: Adicionar campo "prioridade"

#### 1. No seu computador:

```
Banco Local:
┌─────────────────────┐
│ protocolos          │
├─────────────────────┤
│ id                  │
│ codigo_barras       │
│ numero_protocolo    │
│ ...                 │
└─────────────────────┘

Dados locais permanecem intactos ✅
```

#### 2. Você cria a migração:

```powershell
python scripts/create_migration.py "Adiciona campo prioridade"
```

**Arquivo gerado:** `alembic/versions/abc123_adiciona_prioridade.py`

**Conteúdo:**
```python
def upgrade():
    op.add_column('protocolos', sa.Column('prioridade', sa.String(20)))
```

**⚠️ IMPORTANTE:**
- Este arquivo **NÃO tem dados**
- É apenas uma **instrução** de mudança

#### 3. Você commita no Git:

```powershell
git add alembic/versions/abc123_adiciona_prioridade.py
git commit -m "Adiciona campo prioridade"
git push
```

**O que vai para o Git:**
- ✅ Apenas o arquivo de migração (instrução)
- ❌ NÃO vai dados do banco
- ❌ NÃO vai backup

#### 4. No servidor:

```
Banco do Servidor (ANTES):
┌─────────────────────┐
│ protocolos          │
├─────────────────────┤
│ id                  │
│ codigo_barras       │
│ numero_protocolo    │
│ ...                 │
└─────────────────────┘

Dados do servidor: 10.000 protocolos
```

#### 5. Você faz git pull no servidor:

```powershell
git pull
```

**O que recebe:**
- ✅ Arquivo de migração
- ❌ NÃO recebe dados

#### 6. Sistema aplica a migração:

```powershell
python run.py
# Migração aplica automaticamente
```

**O que acontece:**
```
Banco do Servidor (DEPOIS):
┌─────────────────────┐
│ protocolos          │
├─────────────────────┤
│ id                  │
│ codigo_barras       │
│ numero_protocolo    │
│ prioridade          │ ← NOVA COLUNA (vazia inicialmente)
│ ...                 │
└─────────────────────┘

Dados do servidor: 10.000 protocolos ✅ (preservados!)
Campo "prioridade": NULL para todos (pode preencher depois)
```

## ✅ Resumo

| Aspecto | Migração (Alembic) | Dados do Banco |
|---------|-------------------|----------------|
| **O que é?** | Script de mudança | Registros reais |
| **Contém dados?** | ❌ NÃO | ✅ SIM |
| **Onde fica?** | Git (versionado) | Banco (não versionado) |
| **Serve para?** | Alterar estrutura | Armazenar informações |
| **Exemplo** | "Adiciona coluna X" | "Protocolo #123" |

## 🎯 Resposta Direta

### A migração terá dados do servidor ou do seu computador?

**❌ NENHUM DOS DOIS!**

A migração:
- ✅ Contém apenas **instruções** de mudança
- ❌ **NÃO contém dados** de lugar nenhum
- ✅ Quando aplicada, usa os dados que **já existem** no banco

### Como funciona:

1. **Você cria a migração** (no seu PC) → Script Python
2. **Envia para Git** → Apenas o script
3. **No servidor** → Recebe o script
4. **Aplica no banco do servidor** → Usa dados do servidor
5. **Dados permanecem** → Todos os dados do servidor são preservados

## 💡 Analogia

**Migração é como uma receita de bolo:**

```
Receita (Migração):
  "Adicione açúcar" ← Instrução

Bolo (Banco):
  - Farinha (dados existentes)
  - Ovos (dados existentes)
  - + Açúcar (nova estrutura)
```

A receita não contém o bolo, apenas diz como modificá-lo!

## 🔐 Segurança

### Dados sempre ficam no servidor:

- ✅ Banco do servidor: `instance/database.db` (não vai para Git)
- ✅ Dados do servidor: Permanecem no servidor
- ✅ Migrações: Apenas scripts de mudança (vão para Git)

### Não há risco de:

- ❌ Perder dados ao commitar migrações
- ❌ Misturar dados entre computador e servidor
- ❌ Expor dados sensíveis no Git

## ✅ Conclusão

**Migrações são "receitas" de mudança, não contêm dados.**

Quando você cria uma migração no seu computador e aplica no servidor:
- ✅ A **estrutura** muda (colunas, tabelas, etc.)
- ✅ Os **dados** permanecem onde estão (no servidor)
- ✅ Cada banco mantém seus próprios dados

---

**🎯 Resumo: Migrações alteram a ESTRUTURA, dados permanecem no banco onde são aplicadas!**

