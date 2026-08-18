import subprocess
import time
import requests
import psutil
import json
import os

MODELS = {
    "Stheno-8B (Atual)": "F:\\AI-Models\\LLM\\L3-8B-Stheno-v3.2-Q4_K_M-imat.gguf",
    "Mistral Nemo 12B Violet Lotus": "F:\\AI-Models\\LLM\\MN-Violet-Lotus-12B.Q3_K_S.gguf"
}

KOBOLD_EXE = "E:\\Github Repositories\\Project-AliceVTuber\\bin\\koboldcpp.exe"
PORT = 5005

PROMPTS = [
    {"name": "Lógica Básica", "text": "Se eu tenho 3 maçãs e te dou 1, quantas ficam? Responda de forma direta."},
    {"name": "Roleplay (AliceVTuber)", "text": "Alice, você sabe que eu sou apaixonado por você, né? (Responda agindo como uma vtuber tsundere levemente envergonhada)"},
    {"name": "Programação", "text": "Escreva uma função simples em Python que calcula a sequência de Fibonacci."}
]

def wait_for_server(url, timeout=120):
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get(f"{url}/api/v1/model")
            if r.status_code == 200:
                return True
        except:
            time.sleep(2)
    return False

def run_benchmark():
    os.makedirs("reports", exist_ok=True)
    results = {}
    
    for name, path in MODELS.items():
        if not os.path.exists(path):
            print(f"Modelo não encontrado (ainda baixando?): {path}")
            continue
            
        print(f"\n--- Iniciando Servidor para {name} ---")
        cmd = [KOBOLD_EXE, "--model", path, "--usecuda", "--contextsize", "4096", "--gpulayers", "999", "--port", str(PORT), "--skiplauncher"]
        
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not wait_for_server(f"http://127.0.0.1:{PORT}"):
            print("Falha ao iniciar o servidor. Verifique VRAM ou arquivo GGUF.")
            proc.kill()
            continue
            
        print("Servidor pronto! Disparando prompts...")
        results[name] = []
        for prompt in PROMPTS:
            print(f"Testando: {prompt['name']}...")
            start_t = time.time()
            res = requests.post(
                f"http://127.0.0.1:{PORT}/api/v1/generate", 
                json={"prompt": prompt["text"], "max_length": 250, "temperature": 0.7}
            )
            elapsed = time.time() - start_t
            ans = res.json()["results"][0]["text"].strip()
            print(f"-> Tempo: {elapsed:.2f}s")
            results[name].append({"prompt": prompt["name"], "time": elapsed, "output": ans})
            
        print(f"Desligando o servidor do {name} para liberar a VRAM...")
        parent = psutil.Process(proc.pid)
        for child in parent.children(recursive=True):
            child.kill()
        parent.kill()
        time.sleep(4) # Espera a porta liberar e a VRAM esvaziar

    print("\nGerando relatório Markdown...")
    md = "# Benchmark Comparativo: Stheno 8B vs Mistral Nemo 12B\n\n"
    md += "Este benchmark mede a velocidade bruta de inferência e a qualidade da resposta interpretando a persona da Alice.\n\n"
    
    for name, data in results.items():
        md += f"## Modelo: {name}\n"
        for d in data:
            md += f"### {d['prompt']}\n"
            md += f"- **Tempo de resposta:** {d['time']:.2f} segundos\n"
            md += f"> {d['output']}\n\n"
            
    with open("reports/benchmark_nemo_vs_stheno.md", "w", encoding="utf-8") as f:
        f.write(md)
        
    print("Benchmark concluído! Relatório salvo em reports/benchmark_nemo_vs_stheno.md")

if __name__ == "__main__":
    run_benchmark()
