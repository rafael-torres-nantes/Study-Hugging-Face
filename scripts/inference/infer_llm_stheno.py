import subprocess
import time
import requests
import psutil

# Configurações do Stheno 8B
MODEL_PATH = "F:\\AI-Models\\LLM\\L3-8B-Stheno-v3.2-Q4_K_M-imat.gguf"
KOBOLD_EXE = "E:\\Github Repositories\\Project-AliceVTuber\\bin\\koboldcpp.exe"
PORT = 5005

def run_inference(prompt: str):
    print(f"--- Iniciando Inferência com Stheno 8B (Q4_K_M) ---")
    cmd = [KOBOLD_EXE, "--model", MODEL_PATH, "--usecuda", "--contextsize", "4096", "--gpulayers", "999", "--port", str(PORT), "--skiplauncher"]
    
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Aguarda o servidor subir
    started = False
    for _ in range(60):
        try:
            if requests.get(f"http://127.0.0.1:{PORT}/api/v1/model").status_code == 200:
                started = True
                break
        except:
            time.sleep(2)
            
    if not started:
        print("Falha ao carregar o modelo.")
        proc.terminate()
        return

    print(f"\n[Prompt]: {prompt}")
    
    res = requests.post(
        f"http://127.0.0.1:{PORT}/api/v1/generate", 
        json={"prompt": prompt, "max_length": 200, "temperature": 0.8}
    )
    
    print("\n[Resposta do Stheno 8B]:")
    print(res.json()["results"][0]["text"].strip())
    
    # Limpeza / Shutdown Gracioso
    print("\nDesligando servidor e liberando VRAM...")
    parent = psutil.Process(proc.pid)
    for child in parent.children(recursive=True):
        child.terminate()
    parent.terminate()
    proc.wait() # Espera o processo morrer de verdade

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Roda inferência isolada no Stheno 8B.")
    parser.add_argument("--prompt", type=str, default="Crie um poema curto sobre inteligência artificial e sentimentos.", help="O prompt para o modelo.")
    args = parser.parse_args()
    
    run_inference(args.prompt)
