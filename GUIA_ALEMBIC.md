# 📦 Guia de Uso do Alembic - Versionamento de Banco de Dados

## ✅ O que é Alembic?

O **Alembic** é o sistema oficial de migrações do SQLAlchemy. Ele permite:

- ✅ **Versionar mudanças no banco de dados** via Git
- ✅ **Aplicar migrações automaticamente** no servidor
- ✅ **Histórico completo** de todas as alterações
- ✅ **Reversível** (pode desfazer migrações)
- ✅ **Rastreável** (saber quem, quando e o que mudou)

## 🎯 Como Funciona

### Workflow Completo:

```
1. Você altera app/models.py (ex: adiciona nova coluna)
   ↓
2. Criar migração: python -m alembic revision --autogenerate -m "descrição"
   ↓
3. Revisar arquivo de migração gerado em alembic/versions/
   ↓
4. git add alembic/versions/ && git commit && git push
   ↓
5. No servidor: git pull
   ↓
6. No servidor: python -m alembic upgrade head (aplica migrações)
   ↓
7. Pronto! Código e banco atualizados
```

## 🚀 Comandos Principais

### 1. Criar uma Nova Migração (Automática)

Quando você alterou os modelos (`app/models.py`):

```powershell
python -m alembic revision --autogenerate -m "Adiciona campo prioridade aos protocolos"
```

Isso cria um arquivo em `alembic/versions/` com a migração.

### 2. Revisar a Migração Gerada

**IMPORTANTE:** Sempre revise o arquivo gerado antes de commitar!

```powershell
# Abrir o arquivo gerado em alembic/versions/
# Verificar se as mudanças estão corretas
```

### 3. Aplicar Migrações no Servidor

```powershell
# Aplicar todas as migrações pendentes
python -m alembic upgrade head
```

### 4. Ver Status das Migrações

```powershell
# Ver qual migração está aplicada
python -m alembic current

# Ver histórico completo
python -m alembic history
```

### 5. Reverter uma Migração

```powershell
# Reverter para a migração anterior
python -m alembic downgrade -1

# Reverter para uma migração específica
python -m alembic downgrade <revision_id>
```

## 📋 Exemplo Prático

### Cenário: Adicionar campo "prioridade" na tabela protocolos

#### 1. Alterar o modelo:

```python
# app/models.py
class Protocolo(Base):
    # ... campos existentes ...
    prioridade = Column(String(20), nullable=True)  # NOVO CAMPO
```

#### 2. Criar a migração:

```powershell
python -m alembic revision --autogenerate -m "Adiciona campo prioridade aos protocolos"
```

**Saída:**
```
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.autogenerate.compare] Detected added column 'protocolos.prioridade'
Generating alembic/versions/abc123_def456_adiciona_campo_prioridade.py ... done
```

#### 3. Revisar o arquivo gerado:

```python
# alembic/versions/abc123_def456_adiciona_campo_prioridade.py
def upgrade() -> None:
    op.add_column('protocolos', sa.Column('prioridade', sa.String(length=20), nullable=True))

def downgrade() -> None:
    op.drop_column('protocolos', 'prioridade')
```

#### 4. Commitar no Git:

```powershell
git add alembic/versions/abc123_def456_adiciona_campo_prioridade.py
git add app/models.py
git commit -m "Adiciona campo prioridade aos protocolos"
git push
```

#### 5. No servidor:

```powershell
# 1. Backup do banco (recomendado)
Copy-Item instance\database.db instance\backup_antes_prioridade.db

# 2. Parar o sistema
# Ctrl+C

# 3. Atualizar código
git pull

# 4. Aplicar migrações
python -m alembic upgrade head

# 5. Reiniciar sistema
python run.py
```

**Resultado:**
- ✅ Código atualizado
- ✅ Banco atualizado (nova coluna adicionada)
- ✅ Dados existentes preservados
- ✅ Sistema funcionando

## 🔧 Configuração Automática

O sistema está configurado para aplicar migrações automaticamente ao iniciar!

**Não precisa fazer nada manualmente** - as migrações rodam no `startup_event` do FastAPI.

## ⚠️ Importante

### ✅ SEMPRE faça:

1. ✅ **Backup** antes de aplicar migrações no servidor
2. ✅ **Revise** as migrações geradas antes de commitar
3. ✅ **Teste** as migrações localmente primeiro
4. ✅ **Commit** tanto o modelo quanto a migração

### ❌ NUNCA faça:

1. ❌ Editar migrações já aplicadas no servidor
2. ❌ Aplicar migrações com o sistema rodando
3. ❌ Commitar migrações sem revisar
4. ❌ Deletar arquivos de migração já versionados

## 🔄 Migrações Automáticas vs. Manual

### Automático (Atual):

O sistema aplica migrações automaticamente ao iniciar (via `startup_event`).

**Vantagem:** Simples, não precisa lembrar de rodar comandos.

### Manual (Recomendado para Produção):

Aplicar manualmente antes de reiniciar:

```powershell
python -m alembic upgrade head
python run.py
```

**Vantagem:** Mais controle, pode testar migração antes de iniciar sistema.

## 📝 Resumo

| Ação | Comando |
|------|---------|
| Criar migração | `python -m alembic revision --autogenerate -m "descrição"` |
| Aplicar migrações | `python -m alembic upgrade head` |
| Ver status | `python -m alembic current` |
| Ver histórico | `python -m alembic history` |
| Reverter | `python -m alembic downgrade -1` |

## 🎯 Próximos Passos

1. ✅ Alembic está configurado
2. ✅ Estrutura criada
3. ✅ Pronto para usar!

**Teste agora:**

```powershell
# Ver status atual
python -m alembic current

# Criar uma migração inicial (se necessário)
python -m alembic revision --autogenerate -m "Estado inicial do banco"
```

---

**✅ Agora você pode versionar alterações no banco de dados via Git!**

