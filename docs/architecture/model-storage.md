# Arquitetura de Armazenamento de Modelos Locais

## Visão Geral
Visando manter "Uma Única Fonte de Verdade" para modelos com vários gigabytes e evitar duplicação no disco (o que exaure o espaço rapidamente), todos os modelos locais na máquina devem ser centralizados.

## O Desafio Físico
Originalmente, a arquitetura planejava usar o diretório `I:\AI-Models`. Contudo, as varreduras de hardware constataram que **o disco `I:` não existe**. As opções de adaptação recomendadas são:
1. Utilizar a partição com maior espaço livre: `F:\AI-Models` (836 GB livres).
2. Criar uma unidade lógica `I:` usando o comando `subst I: F:\` que mapearia tudo de forma transparente.

## Estrutura Central (Exemplo assumindo F:\AI-Models)
```text
F:\AI-Models\
├── LLM\
│   ├── HuggingFace\
│   ├── GGUF\
│   └── GPTQ\
├── Embeddings\
├── Vision\
├── STT\  (Speech-to-Text, p/ Whisper)
└── TTS\
```

## Regras de Consumo nos Projetos
### 1. Zero Paths Hardcoded
Nenhum projeto Python, Javascript ou de outro tipo no disco deve referenciar caminhos absolutos como `"F:/AI-Models/STT/whisper"`. O caminho não deve ser parte do repositório.

### 2. Uso do `.env`
O caminho físico da máquina deve ser injetado no momento da execução via variáveis de ambiente.

**Exemplo de `.env` (Arquivo local, ignorado pelo git):**
```env
AI_MODELS_DIR=F:/AI-Models
STT_MODELS_DIR=${AI_MODELS_DIR}/STT
LLM_MODELS_DIR=${AI_MODELS_DIR}/LLM
```

**Exemplo de `.env.example` (Arquivo de template, versionado):**
```env
AI_MODELS_DIR=/caminho/para/seus/modelos
STT_MODELS_DIR=${AI_MODELS_DIR}/STT
LLM_MODELS_DIR=${AI_MODELS_DIR}/LLM
```

### 3. Código Python (Design Pattern)
Deve-se utilizar a biblioteca `pathlib` do Python junto com o `dotenv`.

```python
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Define os diretórios raiz de IA extraídos do ambiente
AI_MODELS_DIR = Path(os.getenv("AI_MODELS_DIR", "models/"))
STT_MODELS_DIR = Path(os.getenv("STT_MODELS_DIR", AI_MODELS_DIR / "STT"))

# Path resolvido no momento da inicialização
WHISPER_MODEL_PATH = STT_MODELS_DIR / "faster-whisper-base"
```

## Como adicionar novos modelos?
1. Faça o download para `F:\AI-Models\<Categoria>\`.
2. Se baixado via Hugging Face Hub (que usa `.cache`), utilize links simbólicos ou configure a variável `HF_HOME=F:\AI-Models\HuggingFaceCache` globalmente no Windows para que o próprio Hugging Face salve no lugar certo.
