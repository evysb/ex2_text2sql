import sys
import sqlite3
from pathlib import Path

# Adiciona o diretório raiz do projeto ao sys.path para permitir imports absolutos
sys.path.append(str(Path(__file__).resolve().parent.parent))

import gradio as gr
import src.config as config
from src.database import init_database, get_schema_description, execute_query
from src.llm import get_llm
from src.text2sql import build_sql_prompt, extract_sql, build_answer_prompt, query_llm

def get_db_status() -> str:
    if config.DB_PATH.exists():
        return "🟢 Banco de Dados Carregado (ecommerce.db)"
    return "🔴 Banco de Dados Não Inicializado"

def init_db_ui() -> tuple:
    try:
        init_database(config.DB_PATH)
        schema = get_schema_description(config.DB_PATH)
        return (
            "🟢 Banco de Dados Carregado (ecommerce.db)", 
            "✨ Banco de dados inicializado e populado com sucesso!",
            schema
        )
    except Exception as e:
        return (
            "🔴 Falha na Inicialização", 
            f"❌ Erro ao criar o banco: {str(e)}",
            ""
        )

def process_question_ui(question: str) -> tuple:
    question = question.strip()
    if not question:
        return "", None, "⚠️ Por favor, digite uma pergunta."
        
    # Check if database exists
    if not config.DB_PATH.exists():
        return (
            "", 
            None, 
            "⚠️ O banco de dados não foi inicializado. Por favor, clique no botão 'Criar / Recriar Banco de Dados' na barra lateral primeiro."
        )
        
    # Check if API Key works
    try:
        get_llm()
    except Exception as e:
        return (
            "", 
            None, 
            f"❌ Erro ao inicializar o LLM:\n{str(e)}"
        )
        
    try:
        # 1. Extract schema DDL
        schema = get_schema_description(config.DB_PATH)
        
        # 2. Build SQL generation prompt
        sql_prompt = build_sql_prompt(schema, question)
        messages_sql = [
            {"role": "system", "content": "Você é um assistente especializado em banco de dados e SQL."},
            {"role": "user", "content": sql_prompt}
        ]
        
        # 3. Call LLM for SQL
        raw_sql = query_llm(messages_sql)
        sql_query = extract_sql(raw_sql)
        
        # 4. Execute SQL
        columns, rows = execute_query(config.DB_PATH, sql_query)
        
        # Format results for Gradio Dataframe
        if not rows:
            df_result = gr.Dataframe(value=[], headers=columns, label="Resultados Encontrados")
            explanation = "Nenhum resultado encontrado no banco de dados para a pergunta realizada."
            return sql_query, df_result, explanation
            
        # Limit rows to 20 inside UI for readability
        display_rows = rows[:20]
        df_result = gr.Dataframe(value=display_rows, headers=columns, label="Resultados Encontrados")
        
        # 5. Build answer explanation prompt
        answer_prompt = build_answer_prompt(question, sql_query, columns, rows)
        messages_answer = [
            {"role": "system", "content": "Você é um analista de e-commerce útil e preciso."},
            {"role": "user", "content": answer_prompt}
        ]
        
        # 6. Call LLM for explanation
        explanation = query_llm(messages_answer)
        
        # Add a note if rows were hidden
        if len(rows) > 20:
            explanation += f"\n\n*(Nota: O banco de dados retornou {len(rows)} linhas no total. Exibindo apenas as primeiras 20 na tabela acima.)*"
            
        return sql_query, df_result, explanation
        
    except sqlite3.Error as db_err:
        return (
            sql_query if 'sql_query' in locals() else "", 
            None, 
            f"⚠️ [Erro de Banco de Dados] A consulta SQL gerada possui erros de sintaxe ou referências inválidas:\n\n{str(db_err)}"
        )
    except Exception as e:
        return (
            "", 
            None, 
            f"❌ [Erro Inesperado] Ocorreu um erro no processamento do pipeline:\n\n{str(e)}"
        )

# Custom CSS for Premium Design
custom_css = """
.title-card {
    text-align: center;
    background: linear-gradient(135deg, #5b21b6 0%, #1e1b4b 100%);
    padding: 2rem 1.5rem;
    border-radius: 12px;
    color: white !important;
    margin-bottom: 1.5rem;
    box-shadow: 0 4px 20px rgba(91, 33, 182, 0.25);
}
.title-card h1 {
    font-size: 2.2rem !important;
    font-weight: 800 !important;
    color: white !important;
    margin: 0 !important;
}
.title-card p {
    font-size: 1rem !important;
    color: #c084fc !important;
    margin-top: 0.5rem !important;
}
.status-card {
    border-radius: 8px;
    padding: 0.75rem;
    font-weight: bold;
    text-align: center;
}
.action-button {
    background: linear-gradient(90deg, #6d28d9 0%, #4f46e5 100%) !important;
    color: white !important;
    font-weight: bold !important;
    border: none !important;
    border-radius: 8px !important;
    transition: all 0.3s ease !important;
}
.action-button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(109, 40, 217, 0.4) !important;
}
.example-box {
    background-color: #1e293b !important;
    border-left: 4px solid #6d28d9 !important;
}
"""

# Build Interface (css and theme parameters are passed to launch in Gradio 6)
with gr.Blocks() as demo:
    
    # Header Card
    gr.HTML(
        """
        <div class="title-card">
            <h1>📊 Text2SQL E-commerce Analytics</h1>
            <p>Faça perguntas sobre vendas, produtos e clientes em português e assista o GPT-4o-mini gerar e executar SQL.</p>
        </div>
        """
    )
    
    with gr.Row():
        # Sidebar Control
        with gr.Column(scale=1):
            gr.Markdown("### ⚙️ Painel de Controle")
            
            db_status = gr.Textbox(
                value=get_db_status(), 
                label="Status da Base", 
                interactive=False
            )
            
            btn_init_db = gr.Button("Criar / Recriar Banco de Dados", elem_classes="action-button")
            db_feedback = gr.Markdown()
            
            with gr.Accordion("📋 Schema DDL do Banco (sqlite_master)", open=False):
                schema_viewer = gr.Code(
                    value=get_schema_description(config.DB_PATH) if config.DB_PATH.exists() else "",
                    language="sql",
                    interactive=False
                )
                
            gr.Markdown("---")
            gr.Markdown("💡 **Perguntas de Exemplo (Clique para preencher):**")
            
            examples = [
                ["Quais são os 3 produtos mais caros?"],
                ["Quantos pedidos cada cliente fez?"],
                ["Qual o faturamento total por categoria?"],
                ["Listar clientes de São Paulo que fizeram compras."],
                ["Qual é o ticket médio dos pedidos finalizados?"],
                ["Quais pedidos foram cancelados e qual era o valor total deles?"]
            ]
            
        # Main Query Area
        with gr.Column(scale=2):
            gr.Markdown("### 💬 Assistente Virtual")
            
            question_input = gr.Textbox(
                placeholder="Ex: Qual a cidade que mais gerou faturamento em vendas?",
                label="Faça sua pergunta em português",
                lines=2
            )
            
            with gr.Row():
                btn_clear = gr.ClearButton([question_input], value="Limpar")
                btn_submit = gr.Button("Enviar Consulta", variant="primary", elem_classes="action-button")
                
            gr.Markdown("### 🏁 Pipeline de Execução")
            
            with gr.Row():
                with gr.Column(scale=1):
                    sql_output = gr.Code(
                        label="🧠 SQL Gerado pelo LLM",
                        language="sql",
                        interactive=False
                    )
                with gr.Column(scale=1):
                    explanation_output = gr.Textbox(
                        label="💬 Resposta do Assistente (Linguagem Natural)",
                        interactive=False,
                        lines=5
                    )
            
            results_table = gr.Dataframe(
                interactive=False,
                label="📊 Dados Brutos (Tabela)"
            )


    # Click Handlers
    btn_init_db.click(
        fn=init_db_ui, 
        outputs=[db_status, db_feedback, schema_viewer]
    )
    
    # Examples click loaders
    gr.Examples(
        examples=examples,
        inputs=[question_input],
        label=None
    )
    
    # Submission handler
    btn_submit.click(
        fn=process_question_ui,
        inputs=[question_input],
        outputs=[sql_output, results_table, explanation_output]
    )
    question_input.submit(
        fn=process_question_ui,
        inputs=[question_input],
        outputs=[sql_output, results_table, explanation_output]
    )

if __name__ == "__main__":
    demo.launch(
        server_name="127.0.0.1", 
        server_port=7860,
        theme=gr.themes.Soft(primary_hue="violet", neutral_hue="slate"),
        css=custom_css
    )
