import os
import time
import torch
from PIL import Image

# Configuração de Cache para os Modelos 3D
os.environ["HF_HOME"] = "F:\\AI-Models\\3D"

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "repositories", "TripoSR")))

# Tenta importar o TripoSR e o rembg (para remover o fundo da imagem)
try:
    from tsr.system import TSR
    import rembg
except ImportError as e:
    print(f"ERRO: As dependências não estão instaladas! ({e})")
    print("Execute no terminal:")
    print("pip install rembg trimesh")
    print("pip install git+https://github.com/VAST-AI-Research/TripoSR.git")
    exit(1)

INPUT_IMAGE = "scripts/input_examples/image.png"
OUTPUT_DIR = "scripts/output_examples/3d_generation"

def run_3d_inference():
    print("--- Iniciando Inferência 3D com TripoSR ---")
    
    if not os.path.exists(INPUT_IMAGE):
        print(f"Erro: Imagem de entrada {INPUT_IMAGE} não encontrada.")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print("1. Removendo o fundo da imagem original (Pré-processamento)...")
    # Para o 3D funcionar bem, a imagem não pode ter fundo (precisa ser RGBA transparente)
    image = Image.open(INPUT_IMAGE)
    # Se a imagem for muito grande, redimensionamos para economizar VRAM e ganhar velocidade
    image.thumbnail((512, 512)) 
    image_nobg = rembg.remove(image)

    print("2. Carregando os pesos do TripoSR na GPU (Isso consome ~5GB VRAM)...")
    try:
        # Carrega o modelo (os pesos irão para F:\AI-Models\3D)
        model = TSR.from_pretrained(
            "VAST-AI-Research/TripoSR",
            config_name="config.yaml",
            weight_name="model.ckpt",
        )
        # Otimização FP16 para caber com folga na RTX 5060 Ti
        model.model.half()
        model.to("cuda")
    except Exception as e:
        print(f"Erro ao carregar o modelo CUDA: {e}")
        return

    print("3. Gerando os tensores da Malha 3D (Scene Codes)...")
    start = time.time()
    
    with torch.no_grad():
        # A mágica acontece aqui (image-to-3D)
        scene_codes = model(image_nobg, device="cuda")
        
        print("4. Extraindo geometria e exportando para .obj...")
        meshes = model.extract_mesh(scene_codes)
        
        output_path = os.path.join(OUTPUT_DIR, "output_mesh.obj")
        # O TripoSR permite configurar a resolução da malha (resolution=256 é padrão/rápido)
        meshes[0].export(output_path)

    print(f"\n[SUCESSO] Malha 3D gerada em {time.time() - start:.2f} segundos!")
    print(f"Arquivo salvo em: {output_path}")
    print("Dica: Você pode abrir esse arquivo .obj no Visual Studio Code (com extensão), no Blender ou no Windows 3D Viewer.")

if __name__ == "__main__":
    run_3d_inference()
