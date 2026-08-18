import subprocess
import os

# Paths dos modelos de visão
CLI_PATH = "E:\\Github Repositories\\Project-AliceVTuber\\bin\\llama-cpp\\llama-mtmd-cli.exe"
MODEL_PATH = "F:\\AI-Models\\LLM\\moondream2-text-model-f16.gguf"
MMPROJ_PATH = "F:\\AI-Models\\Vision\\moondream2-mmproj-f16.gguf"

# Vamos baixar uma imagem de teste para o modelo avaliar
TEST_IMAGE = "test_image.jpg"
IMAGE_URL = "https://images.unsplash.com/photo-1541364983171-a8ba01e95cfc?q=80&w=800&auto=format&fit=crop" # Imagem de um cachorro em um campo

def run_vision_inference(prompt: str, image_path: str):
    if not os.path.exists(image_path):
        import urllib.request
        print(f"Imagem {image_path} não encontrada localmente. Baixando imagem padrão de teste...")
        urllib.request.urlretrieve(IMAGE_URL, image_path)

    print("--- Iniciando Inferência Multimodal com Moondream2 ---")
    
    # O llama-mtmd-cli é um fork customizado do llama.cpp otimizado para o moondream2
    cmd = [
        CLI_PATH,
        "-m", MODEL_PATH,
        "--mmproj", MMPROJ_PATH,
        "-i", image_path,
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
    output = result.stdout
    if prompt in output:
        clean_output = output.split(prompt)[-1].strip()
        print(clean_output)
    else:
        print(output)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Roda inferência isolada no Moondream2 Text+Vision.")
    parser.add_argument("--prompt", type=str, default="Describe this image in detail, focusing on the main subject.", help="O prompt para o modelo vision.")
    parser.add_argument("--image", type=str, default=TEST_IMAGE, help="Caminho para o arquivo da imagem.")
    args = parser.parse_args()
    
    run_vision_inference(args.prompt, args.image)
