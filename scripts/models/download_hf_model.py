import argparse
import os
from huggingface_hub import hf_hub_download

# Diretório base onde seus modelos ficam guardados (pode ser substituído pela variável de ambiente AI_MODELS_DIR)
DEFAULT_DIR = os.getenv("AI_MODELS_DIR", "F:\\AI-Models\\LLM")

def download_model(repo_id: str, filename: str, local_dir: str):
    print(f"Iniciando download do modelo...")
    print(f"Repo: {repo_id}")
    print(f"Arquivo: {filename}")
    print(f"Destino: {local_dir}")
    print("-" * 40)
    
    try:
        # hf_hub_download usa cache inteligente, suporta resume (retomada de download interrompido)
        # e organiza o arquivo diretamente na pasta desejada
        path = hf_hub_download(
            repo_id=repo_id,
            filename=filename,
            local_dir=local_dir,
            local_dir_use_symlinks=False # Evita criar symlinks no Windows que podem dar dor de cabeça
        )
        print("\nDownload concluído com sucesso!")
        print(f"O arquivo está salvo em: {path}")
    except Exception as e:
        print(f"\nErro ao baixar o arquivo: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Baixa um arquivo específico de um repositório do Hugging Face Hub.")
    
    parser.add_argument(
        "repo_id", 
        type=str, 
        help="O ID do repositório no Hugging Face (ex: 'mradermacher/MN-Violet-Lotus-12B-GGUF')"
    )
    parser.add_argument(
        "filename", 
        type=str, 
        help="O nome exato do arquivo dentro do repositório (ex: 'MN-Violet-Lotus-12B.Q3_K_S.gguf')"
    )
    parser.add_argument(
        "--local_dir", 
        type=str, 
        default=DEFAULT_DIR, 
        help=f"A pasta de destino (padrão: {DEFAULT_DIR})"
    )
    
    args = parser.parse_args()
    
    # Cria o diretório de destino se não existir
    os.makedirs(args.local_dir, exist_ok=True)
    
    download_model(args.repo_id, args.filename, args.local_dir)
