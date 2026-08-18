import os

readme_contents = {
    "F:/AI-Models/LLM/README.md": """# Large Language Models (LLMs)

Este diretório armazena os modelos de linguagem locais (text-to-text), majoritariamente utilizados para geração de texto, roleplay, chat e agentes autônomos.

## Modelos Presentes
1. **L3-8B-Stheno-v3.2-Q4_K_M-imat.gguf**
   - **O que faz:** Baseado no Llama-3 8B, o Stheno é fine-tunado para alta criatividade, narrativa e roleplay (ideal para a personalidade da AliceVTuber).
   - **Formato/Quantização:** `.gguf` em Q4_K_M (4-bit).
   - **Pré-requisitos:** Ocupa ~5 GB de VRAM/RAM. Requer inferência via `llama.cpp` ou `KoboldCpp`.

2. **moondream2-text-model-f16.gguf**
   - **O que faz:** É a porção "cérebro linguístico" do Moondream2. Usado em conjunto com o projetor de visão para descrever imagens.
   - **Formato/Quantização:** `.gguf` em F16.
   - **Pré-requisitos:** Ocupa ~3 GB. Usado nativamente pelo CLI de visão customizado da AliceVTuber.

## Como Usar
Carregue os caminhos via `.env` nos projetos (ex: `LLM_MODELS_DIR`). Nunca adicione o caminho absoluto via código.
""",
    
    "F:/AI-Models/Vision/README.md": """# Vision Models (Multimodal)

Este diretório contém modelos ou conectores de visão computacional, como adaptadores multimodais (clip, mmproj) que transformam imagens em embeddings compreensíveis por LLMs.

## Modelos Presentes
1. **moondream2-mmproj-f16.gguf**
   - **O que faz:** É o "olho" (vision encoder / projection) do modelo Moondream2. Ele converte a imagem e a projeta no espaço latente do `moondream2-text-model`.
   - **Formato/Quantização:** `.gguf` em F16.
   - **Pré-requisitos:** ~900 MB. Precisa obrigatoriamente ser acoplado com seu respectivo LLM de texto no carregamento do `llama.cpp` (`--mmproj`).

## Como Usar
Projetos como a AliceVTuber usam a variável `VISION_MMPROJ_PATH` no `.env` apontando para este diretório.
""",

    "F:/AI-Models/STT/README.md": """# Speech-to-Text (STT)

Diretório para modelos de reconhecimento de fala. Transcrevem áudio para texto.

## Modelos Utilizados (Mapeados no Cache)
- **faster-whisper-base** e **faster-whisper-large-v3**
   - **O que fazem:** Otimizações em CTranslate2 do modelo Whisper da OpenAI. Oferecem a transcrição de voz extremamente rápida com detecção de idioma (ideal para "ouvir" a sua voz e repassar para o LLM).
   - **Pré-requisitos:** O Base exige quase nenhuma VRAM (<1GB). O Large-v3 requer ~3.5GB em INT8.

*Nota técnica: Os pesos físicos do Whisper atualmente residem nos caches globais do Hugging Face para manter compatibilidade transparente com as bibliotecas Python (Systran).*
""",

    "F:/AI-Models/TTS/README.md": """# Text-to-Speech (TTS)

Modelos que geram áudio/voz a partir de texto.

## Utilização Atual
Modelos como **GPT-SoVITS** pertencem a esta categoria. Atualmente, o GPT-SoVITS gerencia seu próprio diretório de pesos na sua instalação dedicada. Futuros checkpoints de voz clonada da Alice (.pth ou .ckpt) podem ser centralizados aqui para fácil acesso.
""",

    "F:/AI-Models/Embeddings/README.md": """# Embeddings Models

Modelos utilizados estritamente para converter textos, frases e documentos em vetores matemáticos para Vector Databases (RAG - Retrieval-Augmented Generation).

## Utilização
Geralmente usamos modelos pequenos como `all-MiniLM-L6-v2` ou `bge-small-en-v1.5`. Quando baixados via `.gguf` para rodar na CPU, devem ser armazenados aqui. O consumo de recursos é baixo (geralmente < 500 MB).
""",

    "F:/AI-Models/Audio/README.md": """# Audio Models

Modelos focados em processamento, geração ou separação de áudio que não se encaixam estritamente em TTS ou STT (ex: Demucs para separação de hastes, AudioLDM para efeitos sonoros, RVC para voice conversion).
"""
}

for path, content in readme_contents.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

print("READMEs generated in F:/AI-Models/")
