import subprocess
import os

# Paths dos modelos de visão
CLI_PATH = "E:\\Github Repositories\\Project-AliceVTuber\\bin\\llama-cpp\\llama-mtmd-cli.exe"
MODEL_PATH = "F:\\AI-Models\\LLM\\moondream2-text-model-f16.gguf"
MMPROJ_PATH = "F:\\AI-Models\\Vision\\moondream2-mmproj-f16.gguf"

# Vamos baixar uma imagem de teste para o modelo avaliar
TEST_IMAGE = "test_image.jpg"
IMAGE_URL = "https://images.unsplash.com/photo-1541364983171-a8ba01e95cfc?q=80&w=800&auto=format&fit=crop" # Imagem de um cachorro em um campo

def run_vision_inference():
    if not os.path.exists(TEST_IMAGE):
        import urllib.request
        print(f"Baixando imagem de teste: {IMAGE_URL}")
        urllib.request.urlretrieve(IMAGE_URL, TEST_IMAGE)

    print("--- Iniciando Inferência Multimodal com Moondream2 ---")
    prompt = "Describe this image in detail, focusing on the main subject."
    
    # O llama-mtmd-cli é um fork customizado do llama.cpp otimizado para o moondream2
    cmd = [
        CLI_PATH,
        "-m", MODEL_PATH,
        "--mmproj", MMPROJ_PATH,
        "-i", TEST_IMAGE,
        "-p", prompt,
        "-c", "2048",
        "--temp", "0.3"
    ]
    
    print(f"[Prompt]: {prompt}")
    print("Processando imagem (isso pode demorar de 5s a 15s dependendo da GPU)...\n")
    
    # Roda o CLI e captura a saída
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    
    print("[Resposta do Moondream2]:")
    # O CLI geralmente imprime várias informações de log, vamos focar no resultado final
    # A resposta do modelo costuma aparecer após o prompt.
    output = result.stdout
    if prompt in output:
        clean_output = output.split(prompt)[-1].strip()
        print(clean_output)
    else:
        print(output)

if __name__ == "__main__":
    run_vision_inference()
