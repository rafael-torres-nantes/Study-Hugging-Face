import os
import torch
from diffusers import ShapEImg2ImgPipeline
from diffusers.utils import export_to_obj
from PIL import Image

os.environ["HF_HOME"] = "F:\\AI-Models\\3D"
INPUT_IMAGE = "scripts/input_examples/image.png"
OUTPUT_DIR = "scripts/output_examples/3d_generation"

def run_shape_inference():
    print("--- Iniciando Inferência 3D com Shap-E (Modelo Ultraleve) ---")
    
    if not os.path.exists(INPUT_IMAGE):
        print(f"Erro: Imagem de entrada {INPUT_IMAGE} não encontrada.")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print("1. Carregando Shap-E (Ocupa apenas ~2.5 GB VRAM)...")
    
    # Carrega pipeline do Shap-E usando FP16
    pipe = ShapEImg2ImgPipeline.from_pretrained(
        "openai/shap-e-img2img", 
        torch_dtype=torch.float16, 
        variant="fp16"
    )
    pipe = pipe.to("cuda")
    
    print("2. Processando imagem e gerando 3D...")
    
    # O Shap-E não é tão sensível ao fundo quanto o TripoSR, 
    # mas uma imagem limpa também ajuda.
    image = Image.open(INPUT_IMAGE).convert("RGB")
    
    # Gerar modelo (guidance_scale e num_inference_steps podem ser ajustados)
    images = pipe(
        image,
        guidance_scale=3.0,
        num_inference_steps=64,
        frame_resolution=256,
        output_type="mesh"
    ).images
    
    print("3. Exportando geometria para .obj...")
    output_path = os.path.join(OUTPUT_DIR, "output_mesh_shape.obj")
    export_to_obj(images[0], output_path)

    print(f"\n[SUCESSO] Malha 3D gerada com Shap-E!")
    print(f"Arquivo salvo em: {output_path}")

if __name__ == "__main__":
    run_shape_inference()
