# 🚀 Guia Rápido - GitHub

## Passo a Passo Completo

### 1️⃣ No Computador Atual (Primeiro Passo)

```powershell
# Inicializar Git
git init

# Adicionar todos os arquivos
git add .

# Primeiro commit
git commit -m "Versão inicial do sistema"
```

### 2️⃣ Criar Repositório no GitHub

1. Acesse: https://github.com
2. Faça login ou crie conta
3. Clique em **"+"** → **"New repository"**
4. Nome: `controle-protocolos` (ou outro de sua escolha)
5. **NÃO marque** "Add a README file"
6. Clique em **"Create repository"**

### 3️⃣ Conectar e Enviar

```powershell
# Substitua SEU_USUARIO pelo seu usuário do GitHub
git remote add origin https://github.com/SEU_USUARIO/controle-protocolos.git

# Enviar código
git branch -M main
git push -u origin main
```

**💡 Dica:** Se pedir login, use:
- **Usuário:** Seu usuário do GitHub
- **Senha:** Um **Personal Access Token** (não a senha do GitHub)
  - Crie em: GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token

### 4️⃣ No Outro Computador

```powershell
# Clonar
git clone https://github.com/SEU_USUARIO/controle-protocolos.git

# Entrar na pasta
cd controle-protocolos

# Instalar dependências
pip install -r requirements.txt

# Executar
python run.py
```

## 🔄 Atualizar Depois de Fazer Mudanças

### No Computador Original:
```powershell
git add .
git commit -m "Descrição das mudanças"
git push
```

### No Outro Computador:
```powershell
git pull
```

---

**✅ Pronto! Agora você pode trabalhar em qualquer computador!**

