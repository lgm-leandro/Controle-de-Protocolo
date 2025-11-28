# 🗄️ Versionamento de Banco de Dados via Git

## ✅ Sim! Existem Alternativas

Há várias formas de versionar alterações no banco de dados usando Git. Veja as opções:

## 🎯 Opção 1: Alembic (Recomendado) ⭐

**Alembic** é o sistema oficial de migrações do SQLAlchemy. Permite versionar todas as mudanças de schema do banco.

### Como Funciona:

1. **Você cria uma migração** (arquivo Python)
2. **A migração é versionada no Git**
3. **No servidor, aplica as migrações pendentes**
4. **Histórico completo** de todas as mudanças

### Vantagens:

- ✅ Migrações versionadas no Git
- ✅ Histórico completo de mudanças
- ✅ Reversível (pode desfazer)
- ✅ Aplicação automática no servidor
- ✅ Rastreável (quem, quando, o que mudou)

### Como Implementar:

**Já está no `requirements.txt`!** Só precisa configurar.

## 📋 Opção 2: Scripts SQL Versionados

Versionar scripts SQL manualmente em uma pasta `migrations/sql/`.

### Como Funciona:

```
migrations/
  ├── 001_add_login_field.sql
  ├── 002_add_data_fechamento.sql
  └── 003_remove_unique_codigo_barras.sql
```

**No servidor, executa os scripts pendentes.**

## 📦 Opção 3: Dumps SQL Versionados (Não Recomendado)

Versionar dumps completos do banco (arquivos grandes, não recomendado).

## 🌱 Opção 4: Seeds/Dados Iniciais

Versionar scripts para popular dados iniciais (ex: usuários padrão, configurações).

---

## 🚀 Implementação Recomendada: Alembic

Vou configurar o Alembic para você! Isso permitirá:

1. **Criar migrações** quando alterar os modelos
2. **Versionar migrações** no Git
3. **Aplicar automaticamente** no servidor
4. **Histórico completo** de todas as mudanças

### Workflow com Alembic:

```
1. Você altera app/models.py
   ↓
2. Criar migração: alembic revision --autogenerate -m "descrição"
   ↓
3. Revisar arquivo de migração gerado
   ↓
4. git add migrations/ && git commit && git push
   ↓
5. No servidor: git pull
   ↓
6. No servidor: alembic upgrade head (aplica migrações)
   ↓
7. Pronto! Código e banco atualizados
```

---

## ✅ Alembic Já Configurado!

O Alembic foi configurado e está pronto para usar! Veja o arquivo `GUIA_ALEMBIC.md` para instruções detalhadas.

### Estrutura Criada:

```
alembic/
  ├── __init__.py
  ├── env.py              # Configuração do Alembic
  ├── script.py.mako      # Template para migrações
  └── versions/           # Arquivos de migração (versionados no Git)
      └── __init__.py
alembic.ini               # Configuração principal
scripts/
  ├── migrate.py          # Script helper para aplicar migrações
  └── create_migration.py # Script helper para criar migrações
```

### Como Usar Agora:

**1. Criar uma migração:**
```powershell
python scripts/create_migration.py "Descrição da mudança"
```

**2. Aplicar migrações:**
```powershell
python scripts/migrate.py
```

**3. Ou usar diretamente:**
```powershell
python -m alembic revision --autogenerate -m "descrição"
python -m alembic upgrade head
```

### Aplicação Automática:

As migrações são aplicadas **automaticamente** quando o sistema inicia (via `startup_event`).

**Veja o arquivo `GUIA_ALEMBIC.md` para mais detalhes!**

