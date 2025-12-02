# Diagnóstico - Problema de Carregamento no Navegador

## Problema
A página fica apenas carregando quando você tenta acessar pelo navegador.

## Passos para Diagnosticar

### 1. Verificar se o servidor está realmente rodando

No terminal onde o servidor está rodando, você deve ver:
```
INFO: Uvicorn running on http://0.0.0.0:8000
INFO: Application startup complete.
```

### 2. Testar acesso direto

Tente acessar estas URLs diretamente no navegador:

**Opção 1 - Localhost:**
```
http://localhost:8000
http://localhost:8000/auth/login
```

**Opção 2 - IP do servidor:**
Se o servidor está em outra máquina, use o IP:
```
http://[IP_DO_SERVIDOR]:8000
http://[IP_DO_SERVIDOR]:8000/auth/login
```

### 3. Verificar no terminal se há erros

Quando você tenta acessar pelo navegador, verifique se aparecem mensagens de erro no terminal do servidor.

### 4. Testar com curl ou PowerShell

Abra um novo terminal e teste:

**Windows PowerShell:**
```powershell
Invoke-WebRequest -Uri "http://localhost:8000" -UseBasicParsing
```

**Ou:**
```powershell
curl http://localhost:8000
```

### 5. Verificar Firewall

O firewall do Windows pode estar bloqueando a porta 8000. Verifique nas configurações do Firewall.

### 6. Verificar se a porta está livre

Teste se a porta 8000 está realmente em uso:
```powershell
netstat -ano | findstr :8000
```

## Possíveis Causas

1. **Servidor não iniciou completamente** - Verifique o terminal
2. **Firewall bloqueando** - Desative temporariamente para testar
3. **Porta bloqueada** - Tente mudar a porta para 8001
4. **Problema de rede** - Se servidor está em outra máquina, verifique conectividade
5. **Cache do navegador** - Tente limpar cache ou usar modo anônimo
6. **Endereço incorreto** - Verifique se está usando o endereço correto

## Solução Rápida - Mudar Porta

Se nada funcionar, tente mudar a porta:

1. Edite o arquivo `run.py`:
```python
port=8001  # ao invés de 8000
```

2. Reinicie o servidor

3. Acesse: `http://localhost:8001`

## Informações para Diagnóstico

Quando testar, informe:
1. Qual URL você está tentando acessar?
2. O que aparece no terminal quando você tenta acessar?
3. Há alguma mensagem de erro no navegador?
4. O servidor está na mesma máquina ou em outra?

