# Didactic Text2SQL with GPT-4o-mini and SQLite

Este é um projeto didático e modular para demonstrar a criação de um pipeline **Text2SQL** (conversão de linguagem natural em consultas SQL), utilizando o banco de dados SQLite e o modelo **gpt-4o-mini** da OpenAI via API.

---

## 🎯 O que é o projeto e qual problema resolve?

Em sistemas corporativos, os tomadores de decisão geralmente dependem de analistas de dados ou desenvolvedores para traduzir suas perguntas de negócios (ex: *"Qual o faturamento deste mês por categoria?"*) em consultas SQL complexas.

Este projeto resolve esse problema demonstrando de forma prática e puramente educacional como usar um LLM (GPT-4o-mini) para:
1. Ler a estrutura (DDL) de um banco de dados relacional.
2. Traduzir perguntas em português para consultas SQL válidas no dialeto SQLite.
3. Executar essas consultas com segurança no banco de dados.
4. Exibir o resultado de forma tabular amigável no terminal.
5. Traduzir o resultado estruturado em uma resposta clara e natural em português.

---

## 🔄 Paralelo entre Text2SQL e RAG (Retrieval-Augmented Generation)

Embora o Text2SQL pareça uma arquitetura diferente do RAG tradicional, eles compartilham o mesmo princípio fundamental: **fornecer contexto externo relevante ao LLM** para mitigar alucinações.

| Conceito | RAG Tradicional (Documentos) | Text2SQL (Banco de Dados) |
| :--- | :--- | :--- |
| **Fonte de Conhecimento** | PDFs, TXTs, Documentação Interna | Bancos relacionais (SQLite, PostgreSQL, etc.) |
| **Granularidade do Contexto** | *Chunks* de texto recuperados por busca vetorial | O Schema DDL (estruturas `CREATE TABLE`) e chaves estrangeiras |
| **Papel do Prompt** | "Responda à pergunta baseando-se apenas nos trechos..." | "Escreva a consulta SQL com base estritamente no Schema..." |
| **Etapa de Execução** | O modelo responde diretamente usando o texto | O modelo gera um código (SQL) intermediário que é executado por um motor externo |

No Text2SQL, o **Schema do banco equivale aos chunks do RAG**. Sem ele, o modelo alucinaria nomes de colunas, chaves estrangeiras e tabelas inexistentes.

---

## 🛠️ Arquitetura do Pipeline (Passo a Passo)

Abaixo está o fluxo de execução de uma pergunta até a resposta final:

```text
       [ Pergunta em Português ]
                   │
                   ▼
  1. Extração do Schema do Banco (DDL)
                   │
                   ▼
  2. Construção do Prompt de SQL (f-string)
                   │
                   ▼
      [ GPT-4o-mini (OpenAI API) ] ──(Gera SQL Raw)──┐
                                                     │
                                                     ▼
                                       3. Limpeza do SQL (Regex)
                                                     │
                                                     ▼
                                               [ SQL Limpo ]
                                                     │
                   ┌─────────────────────────────────┘
                   ▼
  4. Execução no SQLite (execute_query)
                   │
                   ▼
  5. Formatação do Resultado (ASCII Table)
                   │
                   ▼
  6. Construção do Prompt de Resposta (f-string com JSON dos dados)
                   │
                   ▼
      [ GPT-4o-mini (OpenAI API) ] ──(Explica o Resultado)──┐
                                                            │
                                                            ▼
                                                 [ Resposta Natural ]
```

---

## 🚀 Como Instalar e Configurar

### Pré-requisitos
* Python 3.9 ou superior.
* Uma conta da OpenAI e uma chave de API válida (`OPENAI_API_KEY`).

### Passo 1: Clonar/Preparar a Pasta do Projeto
Certifique-se de que a estrutura de arquivos no diretório está correta:
```text
text2sql_qwen/
├── data/
│   └── ecommerce.db          (gerado na opção 1 do menu)
├── src/
│   ├── config.py
│   ├── database.py
│   ├── llm.py
│   ├── text2sql.py
│   └── main.py
├── requirements.txt
├── README.md
├── .env                      (arquivo com chaves de API - ignore no git)
└── .gitignore
```

### Passo 2: Criar o Ambiente Virtual e Instalar Dependências
No terminal do Windows (PowerShell/CMD) na raiz do projeto:

```powershell
# Criação do ambiente virtual
python -m venv venv

# Ativação do ambiente virtual
.\venv\Scripts\activate

# Instalação das dependências
pip install -r requirements.txt
```

### Passo 3: Configurar a Chave de API da OpenAI
Crie um arquivo chamado `.env` na raiz do projeto contendo a sua chave de API da OpenAI:
```env
OPENAI_API_KEY=sk-proj-sua-chave-aqui...
```

---

## 🏃 Como Executar

### Opção A: Interface de Terminal (CLI)
Para executar no terminal de forma interativa:
```powershell
python src/main.py
```

### Opção B: Interface Web (Gradio)
Para abrir uma bela interface web no seu navegador:
```powershell
python src/app.py
```
Isso iniciará um servidor web local. Basta abrir o endereço exibido no terminal (geralmente `http://127.0.0.1:7860/`) no seu navegador de preferência.

### O que acontece ao executar pela primeira vez?
* **Opção 1 (no menu da CLI ou na barra lateral da Web)**: Criará as tabelas e o seed de dados fictícios em `data/ecommerce.db`.
* **Opção 2 (CLI) ou Envios de Perguntas (Web)**: Utilizará a sua chave da API da OpenAI configurada no `.env` para responder às perguntas.

---

## 💬 Exemplos de Perguntas para Testar


O banco é populado com dados contendo JOINs e variações interessantes. Veja algumas perguntas que o GPT-4o-mini resolve com facilidade:

1. **Simples (Filtros e Agregações):**
   * *"Quais são os clientes cadastrados em São Paulo?"*
   * *"Quais são os 3 produtos mais caros do estoque?"*
2. **Intermediárias (JOINs):**
   * *"Quantos pedidos cada cliente fez?"*
   * *"Qual o faturamento total gerado pela categoria Informática?"*
   * *"Quais produtos foram comprados pela cliente Maria Oliveira?"*
3. **Complexas (Filtros Avançados e Agregações com JOIN):**
   * *"Qual é o ticket médio dos pedidos finalizados?"*
   * *"Quais pedidos foram cancelados e qual era o valor total de cada um deles?"*

---

## 🔁 Como Recriar o Banco do Zero

Se você quiser redefinir os dados para o estado inicial ou adicionar novos registros diretamente nos inserts do arquivo `src/database.py`:
1. Saia do programa no terminal (opção 3).
2. Delete o arquivo `data/ecommerce.db` (ou simplesmente execute o programa e selecione a **Opção 1**). A opção 1 foi desenhada de forma idempotente, utilizando `CREATE TABLE IF NOT EXISTS` e `INSERT OR IGNORE` baseados em PKs e restrições únicas.

---

## 🤖 Como Alternar Modelos

Você pode alternar entre diferentes modelos da OpenAI ou até modelos locais no arquivo `src/config.py`.

### Opções da OpenAI
* **`gpt-4o-mini`** (Padrão): Rápido, extremamente econômico e muito eficaz para SQL.
* **`gpt-4o`**: Maior inteligência geral, ideal para regras de negócios muito complexas.

### Comparativo de Transição (Local vs. API)

Se você preferir rodar de forma 100% offline com um modelo local (como o Qwen-Coder original), você pode restaurar o arquivo `src/llm.py` anterior que utilizava a biblioteca `transformers` de HuggingFace, alterando a variável `MODEL_NAME` em `src/config.py` para `"Qwen/Qwen2.5-Coder-1.5B-Instruct"`.

---

## 🔌 Como Adaptar para Outros Bancos (PostgreSQL, MySQL)

Para portar este projeto didático para um banco de dados real em produção (como PostgreSQL ou MySQL):

1. **Alterar Conexão em `src/database.py`:**
   * Substitua o import `sqlite3` por `psycopg2` (PostgreSQL) ou `mysql-connector-python` (MySQL).
   * Altere a conexão para ler credenciais via variáveis de ambiente (.env).
2. **Atualizar Extração do Schema:**
   * SQLite usa `sqlite_master`. No PostgreSQL/MySQL, você deve extrair o DDL consultando a tabela de sistema `information_schema.columns` e `information_schema.table_constraints`.
3. **Instruir o LLM no Prompt:**
   * Altere a f-string do prompt para explicitar o dialeto desejado:
     ```python
     # Exemplo para PostgreSQL
     "converter uma pergunta em linguagem natural para uma consulta SQL válida no dialeto PostgreSQL."
     ```

---

## ⚠️ Problemas Comuns & Soluções

1. **Erro: "A variável de ambiente 'OPENAI_API_KEY' não está configurada."**
   * *Causa*: O arquivo `.env` não foi criado ou a chave de API não foi carregada no terminal.
   * *Solução*: Crie um arquivo `.env` na raiz do projeto, contendo a chave no formato indicado na seção de instalação.
2. **Erros de Limite de Cota ou Créditos Esgotados (OpenAI API)**
   * *Causa*: Sua conta da OpenAI atingiu os limites de uso gratuito ou não possui créditos ativos para chamadas de API.
   * *Solução*: Verifique seu faturamento no painel de desenvolvedor da OpenAI e recarregue créditos ou altere a chave de API.
3. **Alucinação de Colunas ou Tabelas**
   * *Causa*: O modelo gerou SQL usando tabelas/colunas que não existem no banco de dados.
   * *Solução*: Garanta que o DDL injetado no prompt em `get_schema_description()` descreva claramente os tipos e nomes exatos de todas as colunas relevantes.
4. **Erros de Sintaxe no SQLite**
   * *Causa*: O modelo gerou funções específicas de outros dialetos (ex: tentar usar `NOW()` que não existem no SQLite).
   * *Solução*: O programa captura esses erros do SQLite de forma segura sem travar. O usuário é instruído a refazer a pergunta.
