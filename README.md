# Sistema de Gestão de Protocolos de Atendimento

Sistema web desenvolvido em **FastAPI** para gerenciamento completo de protocolos de atendimento, com controle de lotes e caixas físicas.

## 🚀 Funcionalidades

- ✅ **Cadastro de Protocolos** com código de barras
- ✅ **Gestão de Lotes** para agrupamento de protocolos
- ✅ **Controle de Caixas** físicas com localização
- ✅ **Dashboard** com estatísticas e visão geral
- ✅ **Busca** de protocolos por código de barras, número ou cliente
- ✅ **Rastreamento completo** da localização de cada protocolo
- ✅ **Sistema de autenticação** de usuários
- ✅ **Interface moderna** com Bootstrap 5
- ✅ **Histórico de movimentações** para auditoria

## 📋 Requisitos

- Python 3.11 ou superior
- pip (gerenciador de pacotes Python)

## 🔧 Instalação

### 1. Clone ou baixe o projeto

```bash
cd "C:\Python\Controle de Protocolo"
```

### 2. Crie um ambiente virtual (recomendado)

```bash
python -m venv venv
```

### 3. Ative o ambiente virtual

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Instale as dependências

```bash
pip install -r requirements.txt
```

## 🏃 Como Executar

### 1. Inicie o servidor

```bash
python -m uvicorn app.main:app --reload
```

Ou usando o arquivo diretamente:

```bash
python app/main.py
```

### 2. Acesse o sistema

Abra seu navegador e acesse:
- **http://localhost:8000**

### 3. Faça login

**Credenciais padrão:**
- Email: `admin@admin.com`
- Senha: `admin123`

⚠️ **IMPORTANTE**: Altere a senha do admin após o primeiro acesso em produção!

## 📁 Estrutura do Projeto

```
controle-protocolo/
├── app/
│   ├── __init__.py
│   ├── main.py              # Aplicação principal FastAPI
│   ├── database.py          # Configuração do banco de dados
│   ├── models.py            # Modelos do banco (SQLAlchemy)
│   ├── auth.py              # Sistema de autenticação
│   ├── routes/              # Rotas da aplicação
│   │   ├── auth.py
│   │   ├── dashboard.py
│   │   ├── protocolos.py
│   │   ├── lotes.py
│   │   ├── caixas.py
│   │   └── relatorios.py
│   ├── templates/           # Templates HTML
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── auth/
│   │   ├── protocolos/
│   │   ├── lotes/
│   │   ├── caixas/
│   │   └── relatorios/
│   ├── static/              # Arquivos estáticos
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   └── utils/               # Utilitários (código de barras, PDF, etc.)
├── instance/                # Banco de dados SQLite
├── uploads/                 # Arquivos enviados
├── config.py                # Configurações
├── requirements.txt         # Dependências
└── README.md
```

## 🗄️ Banco de Dados

O sistema usa **SQLite** por padrão (banco de dados em arquivo). O arquivo será criado automaticamente em `instance/database.db` na primeira execução.

### Migração para PostgreSQL (Opcional)

Para usar PostgreSQL em produção, altere no arquivo `config.py`:

```python
DATABASE_URL: str = "postgresql://usuario:senha@localhost/nome_banco"
```

## 📖 Como Usar

### 1. Criar uma Caixa

1. Acesse **Caixas** no menu
2. Clique em **Criar Caixa**
3. Preencha o número e localização física
4. Salve

### 2. Criar um Lote

1. Acesse **Lotes** no menu
2. Clique em **Criar Lote**
3. O sistema sugere um número automaticamente
4. (Opcional) Associe a uma caixa
5. Salve

### 3. Cadastrar Protocolos

1. Acesse **Protocolos** no menu
2. Clique em **Cadastrar Protocolo**
3. Use o leitor de código de barras ou digite manualmente
4. Selecione o lote
5. Preencha as informações opcionais
6. Salve

### 4. Buscar Protocolo

1. Acesse **Protocolos**
2. Use a busca para encontrar por código de barras, número ou cliente
3. Ou use a API: `GET /protocolos/buscar/{codigo_barras}`

## 🔒 Segurança

- Senhas são armazenadas com hash (bcrypt)
- Tokens JWT para autenticação
- Proteção contra SQL Injection (SQLAlchemy ORM)
- Validação de dados com Pydantic

## 🛠️ Tecnologias Utilizadas

- **FastAPI** - Framework web moderno e rápido
- **SQLAlchemy** - ORM para banco de dados
- **SQLite/PostgreSQL** - Banco de dados
- **Bootstrap 5** - Framework CSS
- **Jinja2** - Templates HTML
- **JWT** - Autenticação
- **Pydantic** - Validação de dados

## 📝 Funcionalidades Futuras

- [ ] Geração de etiquetas PDF para lotes e caixas
- [ ] Leitura de código de barras via webcam
- [ ] Integração com leitores USB/Bluetooth
- [ ] Exportação de relatórios para Excel/PDF
- [ ] Gráficos e dashboard avançado
- [ ] API REST completa para integração
- [ ] Sistema de permissões de usuários
- [ ] Backup automático

## 🐛 Solução de Problemas

### Erro ao instalar dependências

Certifique-se de ter Python 3.11+ instalado:
```bash
python --version
```

### Erro ao iniciar o servidor

Verifique se a porta 8000 está livre ou altere no arquivo `app/main.py`:
```python
uvicorn.run("app.main:app", host="0.0.0.0", port=8000)
```

### Banco de dados não criado

O banco será criado automaticamente na primeira execução. Certifique-se de que a pasta `instance/` existe e tem permissão de escrita.

## 📞 Suporte

Para dúvidas ou problemas, consulte a documentação do FastAPI: https://fastapi.tiangolo.com/

## 📄 Licença

Este projeto é de uso interno.

---

**Desenvolvido com FastAPI** ⚡

