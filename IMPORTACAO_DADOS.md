# 📥 Sistema de Importação de Dados

## ✅ Funcionalidade Implementada

O sistema agora possui funcionalidade completa para importar dados via arquivo Excel (XLSX)!

---

## 🎯 O que pode ser importado?

1. **Caixas** - Registros de caixas físicas
2. **Lotes** - Grupos de protocolos
3. **Protocolos** - Protocolos individuais com código de barras

---

## 📋 Como usar

### 1. Baixar o Arquivo Modelo

1. Acesse o menu **"Importar Dados"** no sistema
2. Clique no botão **"Baixar Modelo"**
3. Um arquivo Excel será baixado com a estrutura correta

### 2. Preencher o Arquivo

O arquivo modelo contém **3 planilhas**:

#### 📦 Planilha "Caixas"

| Coluna | Obrigatório | Descrição | Exemplo |
|--------|------------|-----------|---------|
| Numero | ✅ Sim | Número único da caixa | CAIXA-001 |
| Descricao | ❌ Não | Descrição da caixa | Caixa de arquivo 001 |

#### 📚 Planilha "Lotes"

> ⚠️ **Importante:** O número do lote é gerado **automaticamente** pelo sistema seguindo o padrão `Lote - X (DD-MM-AA)`. Não é necessário preencher o número manualmente.

| Coluna | Obrigatório | Descrição | Exemplo |
|--------|------------|-----------|---------|
| Numero_Caixa | ❌ Não | Número da caixa (deve existir) | CAIXA-001 |
| Data_Abertura | ❌ Não | Data de abertura (YYYY-MM-DD) | 2025-11-27 |
| Data_Fechamento | ❌ Não | Data de fechamento (YYYY-MM-DD) | 2025-11-28 |
| Usuario_Login | ❌ Não | Login do usuário criador | admin |
| Status | ❌ Não | aberto, fechado | aberto |
| Observacoes | ❌ Não | Observações adicionais | - |

⚠️ **Importante:** O `Numero_Caixa` deve existir na planilha "Caixas" ou já estar cadastrado no sistema.

#### 📄 Planilha "Protocolos"

| Coluna | Obrigatório | Descrição | Exemplo |
|--------|------------|-----------|---------|
| Numero_do_Atendimento | ✅ Sim | Número do atendimento (código de barras único) | 1234567890123 |
| Numero_Lote | ✅ Sim | Número do lote (deve existir) | Lote - 1 (27-11-25) |
| Data_Atendimento | ❌ Não | Data e hora (YYYY-MM-DD HH:MM:SS ou YYYY-MM-DD) | 2025-11-27 14:30:00 |
| Usuario_Login | ❌ Não | Login do usuário que cadastrou | admin |
| Cliente_Paciente | ❌ Não | Nome do cliente/paciente | João Silva |
| Observacoes | ❌ Não | Observações adicionais | - |

⚠️ **Importante:** 
- O `Numero_Lote` deve existir na planilha "Lotes" ou já estar cadastrado no sistema
- O `Codigo_Barras` deve ser único

### 3. Importar o Arquivo

1. Clique em **"Escolher arquivo"** e selecione seu arquivo Excel preenchido
2. Clique em **"Importar Dados"**
3. Aguarde o processamento

---

## ✅ Validações Automáticas

O sistema valida automaticamente:

- ✅ **Duplicatas:** Não permite importar registros que já existem
- ✅ **Relacionamentos:** Verifica se caixas e lotes existem antes de criar protocolos
- ✅ **Campos obrigatórios:** Valida campos obrigatórios
- ✅ **Formato de dados:** Valida formatos de data e números

---

## 📊 Resultado da Importação

Após a importação, você verá:

- ✅ **Quantidade criada** de cada tipo (Caixas, Lotes, Protocolos)
- ❌ **Lista de erros** (se houver), mostrando qual linha teve problema e o motivo

---

## 🔄 Ordem de Importação

O sistema importa na seguinte ordem:

1. **Caixas** primeiro (necessárias para lotes)
2. **Lotes** segundo (necessários para protocolos)
3. **Protocolos** por último

---

## 💡 Dicas

1. **Comece pelas caixas:** Se seus lotes usam caixas, importe as caixas primeiro
2. **Depois os lotes:** Importe os lotes antes dos protocolos
3. **Por último os protocolos:** Importe os protocolos no final

4. **Requisitos:**
   - Use o arquivo modelo fornecido pelo sistema
   - Mantenha os nomes das planilhas: "Caixas", "Lotes", "Protocolos"
   - Mantenha os nomes das colunas exatamente como no modelo

5. **Formato de datas:**
   - Formatos aceitos: YYYY-MM-DD, DD/MM/YYYY, DD-MM-YYYY
   - Ou deixe em branco se não tiver a data

---

## 🚨 Erros Comuns

### "Caixa já existe"
- A caixa com esse número já está cadastrada no sistema
- **Solução:** Use outro número ou remova do arquivo se já existe

### "Lote não encontrado"
- Você está tentando importar um protocolo em um lote que não existe
- **Solução:** Certifique-se de que o lote foi importado antes ou está na planilha "Lotes"

### "Protocolo já existe"
- O código de barras já está cadastrado
- **Solução:** Verifique duplicatas no arquivo ou remova se já existe no sistema

---

## 📝 Exemplo Prático

### Arquivo Excel de Exemplo:

**Planilha "Caixas":**
```
Numero          | Descricao           | Localizacao_Fisica | Status
CAIXA-001       | Caixa Principal     | Prateleira A-01    | aberta
```

**Planilha "Lotes":**
```
Numero                 | Numero_Caixa | Status
Lote - 1 (27-11-25)    | CAIXA-001    | aberto
```

**Planilha "Protocolos":**
```
Codigo_Barras   | Numero_Lote          | Cliente_Paciente
1234567890123   | Lote - 1 (27-11-25)  | João Silva
1234567890124   | Lote - 1 (27-11-25)  | Maria Santos
```

---

## ✅ Status

**Funcionalidade:** ✅ Completa e Funcional

**Testado:** ✅ Sim

**Pronto para uso:** ✅ Sim

