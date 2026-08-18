import os
import re
from pathlib import Path

def find_hardcoded_paths(root_dir):
    suspicious_patterns = [
        r'C:\\Users\\[^\\]+\\.*model',
        r'I:\\[^\s\'"]*',
        r'C:/Users/[^/]+/.*model',
        r'I:/[^\s\'"]*',
        r'[\'"](?:C|I):[\\/].*?\.gguf[\'"]',
        r'[\'"](?:C|I):[\\/].*?\.safetensors[\'"]',
        r'[\'"](?:C|I):[\\/].*?\.bin[\'"]'
    ]
    
    ignore_dirs = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.cache'}
    results = {}

    for dirpath, dirnames, filenames in os.walk(root_dir):
        # Ignorar diretórios
        dirnames[:] = [d for d in dirnames if d not in ignore_dirs]
        
        for file in filenames:
            if not file.endswith(('.py', '.js', '.ts', '.sh', '.json', '.yaml', '.yml', '.md')):
                continue
                
            filepath = os.path.join(dirpath, file)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    for i, line in enumerate(f):
                        for pattern in suspicious_patterns:
                            if re.search(pattern, line, re.IGNORECASE):
                                if filepath not in results:
                                    results[filepath] = []
                                results[filepath].append((i+1, line.strip()))
                                break
            except UnicodeDecodeError:
                pass

    return results

if __name__ == "__main__":
    print("Iniciando busca por paths hardcoded em E:\\Github Repositories...")
    repo_root = "E:\\Github Repositories"
    hardcoded = find_hardcoded_paths(repo_root)
    
    if not hardcoded:
        print("[PASS] Nenhum path hardcoded foi encontrado nos projetos.")
    else:
        for file, lines in hardcoded.items():
            print(f"[WARNING] {os.path.relpath(file, repo_root)}")
            for line_num, content in lines:
                print(f"    Linha {line_num}: {content[:100]}...")
