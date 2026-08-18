import subprocess
import os

# Paths dos modelos de visão
CLI_PATH = "E:\\Github Repositories\\Project-AliceVTuber\\bin\\llama-cpp\\llama-mtmd-cli.exe"
MODEL_PATH = "F:\\AI-Models\\LLM\\moondream2-text-model-f16.gguf"
MMPROJ_PATH = "F:\\AI-Models\\Vision\\moondream2-mmproj-f16.gguf"

# Vamos baixar uma imagem de teste para o modelo avaliar
# Vamos baixar uma imagem de teste para o modelo avaliar
TEST_IMAGE = r"scripts\input_examples\image.png"
IMAGE_URL = "https://images.unsplash.com/photo-1541364983171-a8ba01e95cfc?q=80&w=800&auto=format&fit=crop" # Imagem de um cachorro em um campo

# Edite essas variáveis para testar diferentes prompts e imagens
IMAGEM_TESTE = TEST_IMAGE
PROMPT_TESTE = "Describe this image in detail, focusing on the main subject."

def run_vision_inference(prompt: str, image_path: str):
    if not os.path.exists(image_path):
        import urllib.request
        print(f"Imagem {image_path} não encontrada localmente. Baixando imagem padrão de teste...")
        # Cria a pasta caso não exista
        os.makedirs(os.path.dirname(image_path), exist_ok=True)
        urllib.request.urlretrieve(IMAGE_URL, image_path)

    print("--- Iniciando Inferência Multimodal com Moondream2 ---")
    
    # O llama-mtmd-cli é um fork customizado do llama.cpp otimizado para o moondream2
    cmd = [
        CLI_PATH,
        "-m", MODEL_PATH,
        "--mmproj", MMPROJ_PATH,
        "--image", image_path,
        "-p", prompt,
        "-c", "2048",
        "--temp", "0.3"
    ]
    
    print(f"[Imagem]: {image_path}")
    print(f"[Prompt]: {prompt}")
    print("Processando imagem (isso pode demorar de 5s a 15s dependendo da GPU)...\n")
    
    # Roda o CLI e captura a saída
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    
    print("[Resposta do Moondream2]:")
    
    # Se houver erro ou stderr, vamos logar
    if result.stderr and result.returncode != 0:
        print(f"Erro na execução da CLI (Código {result.returncode}):\n{result.stderr}")
        return

    output = result.stdout
    if prompt in output:
        clean_output = output.split(prompt)[-1].strip()
        print(clean_output if clean_output else "[A saída do modelo foi vazia]")
    else:
        print(output if output.strip() else "[A saída do modelo foi completamente vazia]")

if __name__ == "__main__":
    run_vision_inference(PROMPT_TESTE, IMAGEM_TESTE)
