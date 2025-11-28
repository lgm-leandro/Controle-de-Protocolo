# Guia de Instalação Rápida

## 📦 Passo a Passo

### 1. Verifique se tem Python instalado

```bash
python --version
```

Deve ser Python 3.11 ou superior.

### 2. Crie e ative ambiente virtual (recomendado)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Execute o sistema

**Opção 1: Usando o script run.py**
```bash
python run.py
```

**Opção 2: Usando uvicorn diretamente**
```bash
python -m uvicorn app.main:app --reload
```

### 5. Acesse no navegador

Abra: **http://localhost:8000**

### 6. Faça login

- **Email:** `admin@admin.com`
- **Senha:** `admin123`

---

## ✅ Pronto!

O sistema está funcionando. O banco de dados será criado automaticamente na pasta `instance/`.

---

## 🐛 Problemas Comuns

### Erro: "No module named 'fastapi'"
**Solução:** Execute `pip install -r requirements.txt` novamente.

### Erro: "Port 8000 is already in use"
**Solução:** Altere a porta no arquivo `run.py`:
```python
port=8001  # ou outra porta disponível
```

### Erro ao criar banco de dados
**Solução:** Certifique-se de que a pasta `instance/` existe e tem permissão de escrita.

---

## 📝 Próximos Passos

1. Acesse o dashboard
2. Crie uma caixa
3. Crie um lote
4. Cadastre protocolos

---

**Dúvidas? Consulte o README.md principal!**

