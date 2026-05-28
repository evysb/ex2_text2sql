import sys
from pathlib import Path

# Adiciona o diretório raiz do projeto ao sys.path para permitir imports absolutos da pasta 'src'
sys.path.append(str(Path(__file__).resolve().parent.parent))

import sqlite3
import src.config as config
from src.database import init_database
from src.llm import get_llm
from src.text2sql import run_text2sql_pipeline

def show_menu() -> None:
    print("=" * 60)
    print("        PROJETO DIDÁTICO TEXT2SQL (QWEN2.5-CODER)")
    print("=" * 60)
    print("O que você deseja fazer?")
    print("1. Criar/recriar banco de exemplo (e-commerce)")
    print("2. Carregar banco existente e começar a fazer perguntas")
    print("3. Sair")
    print("-" * 60)

def ask_questions_loop() -> None:
    # 1. Check if database exists
    if not config.DB_PATH.exists():
        print("\n[ERRO] O banco de dados não foi encontrado em: ", config.DB_PATH)
        print("Por favor, selecione a opção 1 no menu primeiro para inicializar o banco de dados.\n")
        return

    # 2. Load model (this will print loading message only on the first call)
    try:
        get_llm()
    except Exception as e:
        print(f"\n[ERRO] Falha ao carregar o modelo de linguagem: {e}")
        print("Certifique-se de que os pacotes do requirements.txt estão instalados e você tem conexão de rede para baixar o modelo na primeira execução.\n")
        return

    # 3. Enter Q&A loop
    print("\n" + "=" * 60)
    print("Iniciando sessão de perguntas e respostas. Digite 'sair' para voltar ao menu.")
    print("Exemplos de perguntas que você pode fazer:")
    print("  -> Quais são os 3 produtos mais caros?")
    print("  -> Quantos pedidos cada cliente fez?")
    print("  -> Qual o faturamento total por categoria?")
    print("  -> Listar clientes de São Paulo que fizeram compras.")
    print("=" * 60 + "\n")

    while True:
        try:
            question = input("Pergunta: ").strip()
            
            # Empty question check
            if not question:
                continue
                
            # Exit loop check
            if question.lower() == 'sair':
                print("\nEncerrando sessão de perguntas. Voltando ao menu principal...\n")
                break
            
            # Execute Pipeline
            run_text2sql_pipeline(config.DB_PATH, question)
            
        except sqlite3.Error as db_err:
            print("\n[ERRO DE BANCO DE DADOS] A consulta gerada causou uma exceção no SQLite:")
            print(f"  Detalhamento: {db_err}")
            print("Por favor, tente formular a pergunta de outra forma.\n")
        except KeyboardInterrupt:
            print("\nRetornando ao menu principal...")
            break
        except Exception as e:
            print(f"\n[ERRO INESPERADO] Ocorreu um erro no processamento: {e}")
            print("Tentando continuar...\n")

def main() -> None:
    while True:
        show_menu()
        choice = input("Escolha uma opção (1-3): ").strip()
        
        if choice == '1':
            print(f"\nInicializando banco de dados em: {config.DB_PATH}...")
            try:
                init_database(config.DB_PATH)
                print("[SUCESSO] Banco de dados criado e populado com sucesso!\n")
            except Exception as e:
                print(f"[ERRO] Falha ao inicializar banco de dados: {e}\n")
                
        elif choice == '2':
            ask_questions_loop()
            
        elif choice == '3':
            print("\nSaindo do programa. Até mais!")
            sys.exit(0)
            
        else:
            print("\n[AVISO] Opção inválida. Por favor, escolha 1, 2 ou 3.\n")

if __name__ == "__main__":
    main()
