# Como Corrigir o Erro do Alembic no Servidor

## Problema

O servidor está tentando executar migrações que criam tabelas que já existem no banco de dados, resultando em erro:

```
sqlite3.OperationalError: table pendencias already exists
```

## Causa

O banco de dados no servidor já contém as tabelas, mas o Alembic está em uma versão antiga (`467925adb7a8`) e tenta aplicar migrações que criam tabelas já existentes.

## Solução (Recomendada)

Se todas as tabelas já existem no banco de dados do servidor, atualize a versão do Alembic para a mais recente sem executar as migrações:

```bash
python -m alembic stamp head
```

Este comando marca o banco como estando na versão mais recente (`46cef1ad2d1`) sem tentar criar tabelas. É a solução mais rápida e segura.

## Alternativa: Executar Migrações Corrigidas

As migrações foram corrigidas para verificar se as tabelas já existem antes de tentar criá-las. Agora você pode executar:

```bash
python -m alembic upgrade head
```

As migrações agora são "idempotentes" - elas podem ser executadas múltiplas vezes sem erro. Esta opção é mais lenta, mas garante que tudo está sincronizado.

## Verificações

Depois de aplicar a solução, verifique:

1. Versão atual do Alembic:
```bash
python -m alembic current
```

Deve mostrar: `46cef1ad2d1 (head)`

2. Verificar se todas as tabelas existem:
```sql
SELECT name FROM sqlite_master WHERE type='table';
```

Deve incluir: `pendencias`, `cobrancas_particulares`, `cobrancas_historicos`, etc.

## Migrações Corrigidas

As seguintes migrações foram corrigidas para verificar se tabelas/colunas já existem:

- `1321937ea765` - adicionar_tabela_pendencias
- `98ff8f5be7a9` - adicionar_campo_unidade_pendencias
- `02e9a6ea4eb8` - adicionar_tabelas_cobrancas_particulares
- `46cef1ad2d1` - adicionar_campo_permissoes_usuarios

Todas agora verificam a existência antes de criar.

