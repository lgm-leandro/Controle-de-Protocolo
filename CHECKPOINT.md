# 💾 Sistema de Checkpoint (Backup)

Este documento explica como usar o sistema de checkpoint para fazer backup completo do sistema.

## 📋 O que é um Checkpoint?

Um checkpoint é um backup completo do sistema que inclui:
- ✅ Banco de dados SQLite completo
- ✅ Arquivos de configuração (`config.py`, `requirements.txt`, etc.)
- ✅ Migrações do Alembic
- ⚙️ Opcionalmente: arquivos de upload e código fonte

## 🚀 Como Criar um Checkpoint

### Método 1: Checkpoint Básico (Recomendado)

Cria backup do banco de dados e arquivos essenciais:

```bash
python scripts/checkpoint.py
```

### Método 2: Checkpoint Completo (com uploads)

Inclui também os arquivos de upload:

```bash
python scripts/checkpoint.py --uploads
```

### Método 3: Checkpoint Total (com código fonte)

Inclui tudo, incluindo o código fonte:

```bash
python scripts/checkpoint.py --code
```

### Método 4: Checkpoint Completo Total

Inclui uploads e código fonte:

```bash
python scripts/checkpoint.py --uploads --code
```

## 📂 Localização dos Checkpoints

Os checkpoints são salvos automaticamente na pasta:
```
checkpoints/
```

Cada checkpoint tem um nome único com timestamp:
```
checkpoint_YYYYMMDD_HHMMSS.zip
```

Exemplo: `checkpoint_20251201_160634.zip`

## 📋 Listar Checkpoints Existentes

Para ver todos os checkpoints disponíveis:

```bash
python scripts/checkpoint.py --list
```

## 🔄 Como Restaurar um Checkpoint

### Restaurar o Banco de Dados

1. **Pare o servidor** (se estiver rodando)

2. **Extraia o arquivo ZIP** do checkpoint

3. **Faça backup do banco atual** (caso precise restaurar depois):
   ```bash
   copy instance\database.db instance\database.db.backup
   ```

4. **Copie o banco de dados do checkpoint**:
   ```bash
   copy checkpoint_YYYYMMDD_HHMMSS\database.db instance\database.db
   ```

5. **Inicie o servidor novamente**

### Restaurar Arquivos de Configuração

Se necessário, você também pode restaurar outros arquivos do checkpoint:
- `config.py` - Configurações do sistema
- `requirements.txt` - Dependências
- Migrações do Alembic

## ⚠️ Importante

- ✅ **Faça checkpoints regularmente** (diariamente ou antes de mudanças importantes)
- ✅ **Mantenha múltiplos checkpoints** para ter histórico
- ✅ **Armazene checkpoints em local seguro** (disco externo, nuvem, etc.)
- ✅ **Teste a restauração periodicamente** para garantir que funciona

## 🗂️ Estrutura do Checkpoint

Quando extraído, o checkpoint contém:

```
checkpoint_YYYYMMDD_HHMMSS/
├── database.db              # Banco de dados SQLite
├── config.py                # Configurações
├── requirements.txt         # Dependências
├── alembic.ini              # Configuração Alembic
├── alembic/                 # Migrações
│   ├── env.py
│   ├── versions/
│   └── ...
├── CHECKPOINT_INFO.txt      # Informações do backup
└── (opcional) uploads/      # Arquivos de upload
```

## 💡 Dicas

1. **Agende checkpoints automáticos**: Use o Agendador de Tarefas do Windows para executar o script automaticamente
2. **Limpe checkpoints antigos**: Mantenha apenas os últimos N checkpoints para economizar espaço
3. **Backup externo**: Copie os checkpoints para outro local periodicamente
4. **Verifique o tamanho**: Checkpoints grandes podem indicar muitos dados ou arquivos de upload

## 📊 Exemplo de Uso

```bash
# Criar checkpoint básico
python scripts/checkpoint.py

# Listar checkpoints
python scripts/checkpoint.py --list

# Verificar tamanho
dir checkpoints
```

## 🔧 Troubleshooting

### Erro: "Banco de dados não encontrado"
- Verifique se o banco existe em `instance/database.db`
- Execute o sistema uma vez para criar o banco

### Erro: "Permissão negada"
- Feche o servidor antes de criar o checkpoint
- Verifique permissões da pasta `checkpoints/`

### Checkpoint muito grande
- Use `--uploads` apenas quando necessário
- Exclua checkpoints antigos
- Limpe arquivos de upload desnecessários

## 📝 Notas

- O backup do SQLite é feito de forma segura usando backup online
- Os checkpoints são arquivos ZIP comprimidos para economizar espaço
- O script não exclui checkpoints antigos automaticamente (faça manualmente)
- A pasta `checkpoints/` está no `.gitignore` e não será versionada

