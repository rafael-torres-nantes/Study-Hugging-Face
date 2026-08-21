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
    print("pip install -r repositories/TripoSR/requirements.txt")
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
    # O TripoSR exige que a imagem não apenas perca o fundo, mas seja centralizada (resize_foreground)
    # e que o fundo transparente vire um fundo CINZA (0.5), convertendo para RGB 3 canais.
    image = Image.open(INPUT_IMAGE)
    image.thumbnail((512, 512)) 
    
    # Usa a utility do próprio TripoSR
    try:
        from tsr.utils import remove_background, resize_foreground
        import numpy as np
        
        rembg_session = rembg.new_session()
        image = remove_background(image, rembg_session)
        image = resize_foreground(image, 0.85) # Ocupa 85% do quadro
        
        # Faz o alpha blend num fundo cinza
        image = np.array(image).astype(np.float32) / 255.0
        image = image[:, :, :3] * image[:, :, 3:4] + (1 - image[:, :, 3:4]) * 0.5
        image_nobg = Image.fromarray((image * 255.0).astype(np.uint8))
    except Exception as e:
        print(f"Erro no pré-processamento da imagem: {e}")
        return

    print("2. Carregando os pesos do TripoSR na GPU (Isso consome ~5GB VRAM)...")
    try:
        # Carrega o modelo em half-precision (FP16) para economizar MUITA VRAM
        model = TSR.from_pretrained(
            "stabilityai/TripoSR",
            config_name="config.yaml",
            weight_name="model.ckpt",
        )
        model.renderer.to("cuda") # Necessário mover o renderer explicitamente em algumas versões
        model.to("cuda")
        
        # Limpa cache antes da inferência
        torch.cuda.empty_cache()
    except Exception as e:
        print(f"Erro ao carregar o modelo CUDA: {e}")
        return

    print("3. Gerando os tensores da Malha 3D (Scene Codes)...")
    start = time.time()
    
    with torch.no_grad():
        # A mágica acontece aqui (image-to-3D)
        scene_codes = model(image_nobg, device="cuda")
            
        print("4. Extraindo geometria e exportando para .obj...")
        # A resolução voltou para 256 (alta qualidade) agora que o CUDA está corrigido!
        meshes = model.extract_mesh(scene_codes, has_vertex_color=True, resolution=256)
        
        output_path = os.path.join(OUTPUT_DIR, "output_mesh.obj")
        meshes[0].export(output_path)

    print(f"\n[SUCESSO] Malha 3D gerada em {time.time() - start:.2f} segundos!")
    print(f"Arquivo salvo em: {output_path}")
    print("Dica: Você pode abrir esse arquivo .obj no Visual Studio Code (com extensão), no Blender ou no Windows 3D Viewer.")

if __name__ == "__main__":
    run_3d_inference()
