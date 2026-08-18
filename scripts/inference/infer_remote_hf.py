import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

# Carrega as variáveis de ambiente do .env para pegar o HF_TOKEN
load_dotenv()

# Edite essas variáveis para testar diferentes modelos remotamente
MODEL_ID = "grimjim/Magnolia-Mell-v1-12B"
PROMPT_TESTE = "Can you please let us know more details about your "

def run_remote_inference():
    print(f"--- Iniciando Inferência Remota via Hugging Face API ---")
    print(f"Modelo: {MODEL_ID}")
    
    # Validação do Token
    token = os.environ.get("HF_TOKEN")
    if not token or token.startswith("hf_XXX"):
        print("Erro: Por favor, configure um HF_TOKEN válido no seu arquivo .env")
        return

    # Instancia o cliente usando o provedor featherless-ai
    client = InferenceClient(
        provider="featherless-ai",
        api_key=token,
    )

    print(f"\n[Prompt]: {PROMPT_TESTE}")
    print("Aguardando resposta do servidor (Serverless Inference)...\n")
    
    try:
        # A chamada de geração de texto
        result = client.text_generation(
            PROMPT_TESTE,
            model=MODEL_ID,
        )
        
        print("[Resposta Remota]:")
        # O text_generation geralmente retorna o texto completado diretamente na string
        print(result)
        
    except Exception as e:
        print(f"Erro ao chamar a API remota: {e}")

if __name__ == "__main__":
    run_remote_inference()
