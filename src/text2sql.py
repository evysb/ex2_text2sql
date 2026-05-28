import re
import json
from pathlib import Path
from typing import Tuple, List
from src.llm import query_llm
from src.database import get_schema_description, execute_query

def build_sql_prompt(schema: str, question: str) -> str:
    """
    Constructs the prompt for SQL generation using the database DDL schema and user question.
    """
    return f"""Você é um especialista em SQL. Sua tarefa é converter uma pergunta em linguagem natural para uma consulta SQL válida no dialeto SQLite.

Schema do banco de dados:
{schema}

Regras:
- Use apenas as tabelas e colunas que existem no schema acima.
- Retorne APENAS a consulta SQL, sem explicações, sem markdown, sem comentários.
- Use JOINs quando precisar combinar tabelas.
- Se a pergunta não puder ser respondida com este schema, retorne: SELECT 'pergunta fora do escopo' AS erro;

Pergunta:
{question}

SQL:"""

def extract_sql(raw_output: str) -> str:
    """
    Extracts the clean SQL string from model generation using regex.
    Handles markdown blocks (```sql ... ``` or ``` ... ```) and plain text.
    Cleans trailing comments or extra text.
    """
    # 1. Regex search for markdown blocks
    match = re.search(r"```(?:sql)?\s*(.*?)```", raw_output, re.DOTALL | re.IGNORECASE)
    if match:
        sql = match.group(1)
    else:
        sql = raw_output
        
    sql = sql.strip()
    
    # 2. Split on semicolon to drop trailing notes/explanations if any
    if ";" in sql:
        parts = sql.split(";")
        for part in parts:
            part_clean = part.strip()
            # If the part starts with a query keyword, use it
            if part_clean.lower().startswith(("select", "with", "insert", "update", "delete", "create", "drop", "alter")):
                sql = part_clean + ";"
                break
        else:
            sql = parts[0].strip() + ";"
            
    # 3. Remove block comments /* ... */
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    
    # 4. Remove single line comments
    lines = [line for line in sql.split("\n") if not line.strip().startswith("--")]
    sql = "\n".join(lines).strip()
    
    # Ensure it ends with a semicolon
    sql = sql.rstrip(";")
    if sql:
        sql += ";"
        
    return sql

def print_table(columns: List[str], rows: List[Tuple]) -> None:
    """
    Prints the query results as an aligned ASCII table.
    Calculates widths dynamically and limits to max 20 rows.
    """
    if not columns:
        print("Tabela vazia (sem colunas).")
        return
        
    if not rows:
        print("Nenhum resultado encontrado (0 linhas).")
        return
        
    # Limit rows to 20
    display_rows = rows[:20]
    total_rows = len(rows)
    hidden_rows = total_rows - len(display_rows)
    
    # Calculate column widths dynamically
    col_widths = []
    for col_idx, col_name in enumerate(columns):
        max_w = len(str(col_name))
        for row in display_rows:
            val_str = str(row[col_idx]) if row[col_idx] is not None else "NULL"
            max_w = max(max_w, len(val_str))
        col_widths.append(max_w)
        
    # Top and bottom border structures
    border_line = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"
    
    # Build header line
    header_parts = []
    for i, col_name in enumerate(columns):
        header_parts.append(f" {str(col_name).ljust(col_widths[i])} ")
    header_line = "|" + "|".join(header_parts) + "|"
    
    print(border_line)
    print(header_line)
    print(border_line.replace("-", "="))  # Distinct separator for headers
    
    # Print data rows
    for row in display_rows:
        row_parts = []
        for i, val in enumerate(row):
            val_str = str(val) if val is not None else "NULL"
            # Right-align numeric types for cleaner display
            if isinstance(val, (int, float)):
                row_parts.append(f" {val_str.rjust(col_widths[i])} ")
            else:
                row_parts.append(f" {val_str.ljust(col_widths[i])} ")
        print("|" + "|".join(row_parts) + "|")
        
    print(border_line)
    
    # Display count of hidden rows if applicable
    if hidden_rows > 0:
        print(f"(* Exibindo as primeiras 20 linhas. {hidden_rows} linha(s) oculta(s) de {total_rows} no total.)")

def build_answer_prompt(question: str, sql: str, columns: List[str], rows: List[Tuple]) -> str:
    """
    Constructs the prompt for explaining query results in Portuguese.
    """
    # Convert query results to dictionary objects for the LLM
    results_list = []
    for row in rows[:20]:  # Limit rows passed to prompt to avoid context bloating
        results_list.append(dict(zip(columns, row)))
        
    results_json = json.dumps(results_list, ensure_ascii=False, indent=2)
    
    return f"""Você é um analista de dados especialista em e-commerce. Sua tarefa é explicar o resultado de uma consulta ao banco de dados em português de forma clara, concisa e natural.

Pergunta do usuário:
{question}

Consulta SQL executada:
{sql}

Resultado da consulta (JSON):
{results_json}

Regras:
- Responda em no máximo 1 ou 2 frases curtas e diretas.
- Baseie-se APENAS nos dados fornecidos no resultado da consulta. Não invente nenhuma informação extra.
- Se o resultado for vazio, explique que nenhum dado correspondente foi encontrado.
- Se houver algum erro ou se o resultado contiver a mensagem de pergunta fora do escopo, informe que a pergunta não pôde ser respondida com as informações do banco de dados de e-commerce.

Resposta em português:"""

def run_text2sql_pipeline(db_path: Path, question: str) -> None:
    """
    Executes the entire Text2SQL pipeline:
    1. Extracts schema.
    2. Generates SQL and cleans it.
    3. Prints & executes SQL.
    4. Displays tabular results.
    5. Explains results via LLM.
    
    Note: Database exceptions are NOT caught here, allowing main.py to handle them.
    """
    # 1. Schema extraction
    schema = get_schema_description(db_path)
    
    # 2. Generate SQL query
    sql_prompt_content = build_sql_prompt(schema, question)
    messages_sql = [
        {"role": "system", "content": "Você é um assistente especializado em banco de dados e SQL."},
        {"role": "user", "content": sql_prompt_content}
    ]
    
    raw_sql_output = query_llm(messages_sql)
    sql_query = extract_sql(raw_sql_output)
    
    print("\n--- SQL gerado ---")
    print(sql_query)
    
    # 3. Execute SQL (this can throw sqlite3 errors)
    columns, rows = execute_query(db_path, sql_query)
    
    print("\n--- Resultado ---")
    print_table(columns, rows)
    
    # 4. Generate and display explanation
    answer_prompt_content = build_answer_prompt(question, sql_query, columns, rows)
    messages_answer = [
        {"role": "system", "content": "Você é um analista de e-commerce útil e preciso."},
        {"role": "user", "content": answer_prompt_content}
    ]
    
    explanation = query_llm(messages_answer)
    
    print("\n--- Resposta ---")
    print(explanation)
    print()
