import subprocess
import time
import requests
import psutil

# Configurações do Mistral Nemo 12B
MODEL_PATH = "F:\\AI-Models\\LLM\\MN-Violet-Lotus-12B.Q2_K.gguf"
KOBOLD_EXE = "E:\\Github Repositories\\Project-AliceVTuber\\bin\\koboldcpp.exe"
PORT = 5005

def run_inference(prompt: str):
    print(f"--- Iniciando Inferência com Mistral Nemo 12B (Q2_K) ---")
    cmd = [KOBOLD_EXE, "--model", MODEL_PATH, "--usecuda", "--contextsize", "4096", "--gpulayers", "999", "--port", str(PORT), "--skiplauncher"]
    
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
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
        json={"prompt": prompt, "max_length": 300, "temperature": 0.7}
    )
    
    print("\n[Resposta do Mistral Nemo 12B]:")
    print(res.json()["results"][0]["text"].strip())
    
    print("\nDesligando servidor e liberando VRAM...")
    parent = psutil.Process(proc.pid)
    for child in parent.children(recursive=True):
        child.terminate()
    parent.terminate()
    proc.wait()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Roda inferência isolada no Mistral Nemo 12B.")
    parser.add_argument("--prompt", type=str, default="Escreva uma breve história sobre um astronauta descobrindo uma flor em Marte.", help="O prompt para o modelo.")
    args = parser.parse_args()
    
    run_inference(args.prompt)
