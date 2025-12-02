# Solução: Página não carrega no navegador

## Problema
O navegador mostra "não consegue encontrar a página" ao acessar `http://localhost:8000/health`.

## Diagnóstico Rápido

### 1. Verificar se o servidor está rodando

No terminal onde você executou `python run.py`, verifique se aparece:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

**Se NÃO aparecer "Application startup complete"**, o servidor está travado durante a inicialização.

### 2. Verificar se a porta está em uso

Abra um **novo terminal** e execute:

```powershell
netstat -ano | findstr :8000
```

**Se não aparecer nada**, a porta 8000 não está em uso = servidor não está rodando.

**Se aparecer algo como:**
```
TCP    0.0.0.0:8000           0.0.0.0:0              LISTENING       1234
```
O servidor está escutando na porta 8000.

### 3. Testar com PowerShell

Abra um **novo terminal** e execute:

```powershell
Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing
```

Ou mais simples:
```powershell
curl http://localhost:8000/health
```

**Se funcionar**, você verá `{"status": "ok", "message": "Servidor está funcionando"}`.

**Se não funcionar**, aparecerá erro de conexão.

### 4. Testar com IP direto

Tente acessar usando o IP 127.0.0.1 ao invés de localhost:

```
http://127.0.0.1:8000/health
```

## Soluções

### Solução 1: Servidor travado na inicialização

**Sintoma:** Terminal mostra que está iniciando mas nunca mostra "Application startup complete".

**Ação:**
1. Pare o servidor (Ctrl+C)
2. Execute novamente e observe as mensagens
3. Se travar nas migrações, pode demorar alguns segundos

### Solução 2: Porta em uso por outro processo

**Sintoma:** Erro "Port 8000 is already in use"

**Ação:**
1. Encontre o processo usando a porta:
```powershell
netstat -ano | findstr :8000
```
2. Encerre o processo ou mude a porta no `run.py`:
```python
port=8001  # ao invés de 8000
```

### Solução 3: Firewall bloqueando

**Sintoma:** Nada funciona, nem localhost nem IP

**Ação:**
1. Desative temporariamente o Firewall do Windows para testar
2. Se funcionar, adicione exceção no Firewall para a porta 8000

### Solução 4: Servidor não iniciou corretamente

**Ação:**
1. Pare o servidor (Ctrl+C se estiver rodando)
2. Execute novamente:
```powershell
python run.py
```
3. Aguarde até aparecer "Application startup complete"
4. Tente acessar novamente

### Solução 5: Problema com localhost

Tente usar o IP direto:
```
http://127.0.0.1:8000/health
http://127.0.0.1:8000/auth/login
```

### Solução 6: Mudar porta

Edite `run.py`:
```python
port=8001
```

Reinicie o servidor e acesse:
```
http://localhost:8001/health
```

## Verificação Final

Execute este script de teste (crie o arquivo `test_server.py` e execute):

```bash
python test_server.py
```

Este script vai testar se o servidor está respondendo.

## Informações Importantes

1. **O servidor precisa mostrar "Application startup complete"** para estar realmente pronto
2. **Se você acessar ANTES do startup completar**, a página ficará carregando
3. **O endpoint `/health` não precisa de autenticação** e deve responder imediatamente

## Próximos Passos

Se nenhuma solução funcionar, informe:

1. O que aparece no terminal quando você executa `python run.py`?
2. O terminal mostra "Application startup complete"?
3. O que acontece quando você executa `curl http://localhost:8000/health`?
4. Há alguma mensagem de erro no terminal?

