# 🖥️ Como Executar o Sistema no Servidor

## 📋 Passo a Passo Completo

### 1️⃣ Clonar o Repositório (Primeira Vez)

1. Abra o **GitHub Desktop** no servidor
2. No menu: **File** → **Clone repository**
3. Vá na aba **"GitHub.com"**
4. Selecione o repositório `controle-protocolos`
5. Escolha onde clonar (ex: `C:\Python\controle-protocolos`)
6. Clique em **"Clone"**

### 2️⃣ Instalar Dependências

1. Abra o **PowerShell** no servidor
2. Navegue até a pasta do projeto:
   ```powershell
   cd C:\Python\controle-protocolos
   ```
3. Instale as dependências:
   ```powershell
   pip install -r requirements.txt
   ```
   
   **⏱️ Isso pode demorar alguns minutos na primeira vez.**

### 3️⃣ Executar o Sistema

#### Opção 1: Usando o script run.py (Recomendado)

```powershell
python run.py
```

#### Opção 2: Usando uvicorn diretamente

```powershell
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4️⃣ Verificar se Está Funcionando

Você verá mensagens no terminal:
```
✅ Sistema iniciado com sucesso!
👤 Usuário admin padrão: admin
🔑 Senha padrão: admin123
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### 5️⃣ Acessar o Sistema

No navegador, acesse:
- **No próprio servidor**: `http://localhost:8000`
- **De outros computadores na rede**: `http://IP_DO_SERVIDOR:8000`

**Para descobrir o IP do servidor:**
```powershell
ipconfig
```
Procure por "IPv4 Address" (ex: `192.168.1.100`)

---

## 🔄 Atualizar Sistema no Servidor (Quando Houver Mudanças)

### Quando você fizer mudanças no seu computador e enviar para GitHub:

1. **No servidor, abra o GitHub Desktop**
2. Clique em **"Fetch origin"** (verificar atualizações)
3. Se houver atualizações, aparecerá **"Pull origin"**
4. Clique em **"Pull origin"** (baixar mudanças)
5. **Parar o sistema** (pressione Ctrl+C no terminal)
6. **Reiniciar o sistema:**
   ```powershell
   python run.py
   ```

---

## 🚀 Executar em Segundo Plano (Opcional)

Se quiser que o sistema rode mesmo depois de fechar o terminal:

### Windows (usando PowerShell):

```powershell
Start-Process python -ArgumentList "run.py" -WindowStyle Hidden
```

### Ou usar um arquivo .bat:

Crie um arquivo `iniciar_servidor.bat`:
```batch
@echo off
cd /d C:\Python\controle-protocolos
python run.py
pause
```

Execute clicando duas vezes no arquivo.

---

## 🔧 Verificar se Está Rodando

### Ver processos Python:

```powershell
Get-Process python
```

### Ver porta 8000 em uso:

```powershell
netstat -ano | findstr :8000
```

### Parar o sistema:

1. Pressione **Ctrl+C** no terminal onde está rodando
2. Ou feche o terminal

---

## ⚙️ Configurações Importantes

### Alterar Porta (se 8000 estiver ocupada):

Edite o arquivo `run.py`:
```python
uvicorn.run(
    "app.main:app",
    host="0.0.0.0",
    port=8001,  # Mude aqui (ex: 8001, 8002, etc.)
    reload=True
)
```

### Alterar IP de Acesso:

O sistema já está configurado para aceitar conexões de qualquer IP (`host="0.0.0.0"`).

Se quiser restringir a apenas localhost:
```python
host="127.0.0.1"  # Apenas localhost
```

---

## 📋 Checklist de Execução

### Primeira Instalação:
- [ ] Clonar repositório do GitHub
- [ ] Instalar dependências (`pip install -r requirements.txt`)
- [ ] Executar sistema (`python run.py`)
- [ ] Verificar mensagem de sucesso
- [ ] Acessar no navegador
- [ ] Fazer login (admin / admin123)

### Atualizações Futuras:
- [ ] Parar sistema (Ctrl+C)
- [ ] Fazer Pull no GitHub Desktop
- [ ] Reiniciar sistema (`python run.py`)

---

## 🆘 Problemas Comuns

### Erro: "No module named 'fastapi'"
**Solução**: Instale as dependências:
```powershell
pip install -r requirements.txt
```

### Erro: "Port 8000 is already in use"
**Solução**: 
1. Pare o processo que está usando a porta
2. Ou altere a porta no `run.py`

### Erro: "Permission denied"
**Solução**: Execute o PowerShell como Administrador

### Sistema não acessível de outros computadores
**Solução**: 
1. Verifique se o firewall permite conexões na porta 8000
2. Verifique se está usando `host="0.0.0.0"` no `run.py`

---

## 🔐 Firewall (Importante!)

Para outros computadores acessarem o servidor, configure o firewall:

### Windows Firewall:

1. Abra **Windows Defender Firewall**
2. Clique em **"Configurações avançadas"**
3. Clique em **"Regras de entrada"** → **"Nova regra"**
4. Escolha **"Porta"** → **"Próximo"**
5. Escolha **"TCP"** e digite **8000** → **"Próximo"**
6. Escolha **"Permitir conexão"** → **"Próximo"**
7. Marque todas as opções → **"Próximo"**
8. Nome: "Sistema de Protocolos" → **"Concluir"**

---

## 📝 Resumo Rápido

### Primeira Vez:
```powershell
# 1. Clonar (via GitHub Desktop)
# 2. Instalar dependências
cd C:\Python\controle-protocolos
pip install -r requirements.txt

# 3. Executar
python run.py
```

### Depois:
```powershell
# Atualizar código (via GitHub Desktop: Pull)
# Parar sistema (Ctrl+C)
# Reiniciar
python run.py
```

---

## ✅ Pronto!

O sistema estará rodando e acessível na rede!

**Acesse:**
- Local: `http://localhost:8000`
- Rede: `http://IP_DO_SERVIDOR:8000`

**Login padrão:**
- Usuário: `admin`
- Senha: `admin123`

---

**Dúvidas? Consulte:**
- `INSTALACAO_SERVIDOR.md` - Guia de instalação
- `README.md` - Documentação completa


