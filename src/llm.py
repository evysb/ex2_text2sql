import os
from openai import OpenAI
import src.config as config

# Module-level variable for caching client
_client = None

def get_llm():
    """
    Lazy loads and returns the OpenAI client.
    Ensures it is initialized only once per session.
    """
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "A variável de ambiente 'OPENAI_API_KEY' não está configurada.\n"
                "Crie um arquivo '.env' na raiz do projeto contendo:\n"
                "OPENAI_API_KEY=seu-token-aqui"
            )
        print(f"\n[LLM] Inicializando cliente OpenAI para o modelo '{config.MODEL_NAME}'...")
        _client = OpenAI(api_key=api_key)
        print("[LLM] Cliente inicializado com sucesso!\n")
    return _client

def query_llm(messages: list) -> str:
    """
    Sends the list of messages to the OpenAI API and returns the response.
    """
    client = get_llm()
    
    # Call OpenAI Chat Completions API
    response = client.chat.completions.create(
        model=config.MODEL_NAME,
        messages=messages,
        temperature=config.GENERATION_CONFIG["temperature"],
        top_p=config.GENERATION_CONFIG["top_p"],
        max_tokens=config.GENERATION_CONFIG["max_new_tokens"],
    )
    
    # Return response content
    return response.choices[0].message.content.strip()
