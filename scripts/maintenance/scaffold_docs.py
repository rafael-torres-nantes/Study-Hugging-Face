import os

docs = {
    "docs/01-hugging-face-ecosystem/overview.md": """# Ecossistema Hugging Face
O ecossistema Hugging Face (HF) tornou-se o padrão "de facto" (o "GitHub do Machine Learning") para a comunidade de IA.

## Componentes Principais
1. **Hub (huggingface.co):** Um repositório centralizado estilo Git, que hospeda Modelos (pesos), Datasets e Spaces (Aplicações demo).
2. **Transformers:** A biblioteca open-source central. Fornece APIs unificadas para baixar e instanciar arquiteturas famosas (Llama, BERT, Whisper) com poucas linhas de código.
3. **Datasets:** Biblioteca para processamento eficiente de dados em streaming e com mapeamento em memória (usando Apache Arrow).
4. **Tokenizers:** Ferramenta ultrarrápida (em Rust) para converter texto puro em tokens numéricos.
5. **PEFT & TRL:** Bibliotecas para Parameter-Efficient Fine-Tuning (treinar grandes modelos em GPUs pequenas) e Transformer Reinforcement Learning (alinhamento via RLHF).
6. **Accelerate:** Simplifica o treinamento distribuído entre várias GPUs ou o offloading entre GPU/CPU.

## Vantagens
- **Abstração:** Você pode trocar o modelo trocando apenas a string do repositório, mantendo 90% do código idêntico.
- **Comunidade:** Todos os modelos "open-weights" saem no HF quase imediatamente.
""",
    
    "docs/02-model-hub/hub.md": """# Model Hub

O Model Hub é um servidor Git-based otimizado para Large File Storage (Git LFS).
Cada repositório na plataforma tem `Branches`, `Commits`, `Revisions` e `Tags`.

## Funcionalidades
- **Model Cards (`README.md`):** É o currículo do modelo. Detalha arquitetura, viés (bias), licenciamento e como usar.
- **Arquivos Físicos:** Modelos podem ser baixados em `.bin` (legado, vulnerável a código arbitrário via `pickle`), `.safetensors` (novo padrão, seguro e rápido), ou `.gguf` (para inferência CPU/Llama.cpp).
- **Huggingface_hub API:** Você pode manipular os repositórios diretamente pelo terminal ou Python via pacote `huggingface_hub`.

### Como descobrir modelos
Você usa os **Tasks** ou **Tags** no Hub:
- *Causal LM / Text Generation:* Para ChatGPT-likes (Llama 3, Qwen, Mistral).
- *Feature Extraction:* Para Embeddings (RAG).
- *Automatic Speech Recognition:* Whisper, para transcrever áudio.
""",

    "docs/03-datasets/datasets.md": """# Datasets e Pipeline de Dados

A biblioteca `datasets` da Hugging Face revolucionou o treinamento em PyTorch ao usar **Apache Arrow**, um formato em memória que evita estourar a RAM, carregando apenas a página de dados necessária.

## Features
- **Streaming (`streaming=True`):** Não baixa o dataset inteiro. Lê pedaço por pedaço da internet. Excelente para testar antes de rodar num dataset de 2 TB (como The Pile).
- **Splits:** Separação canônica em `train`, `validation` e `test`.
- **Preprocessamento com `.map()`:** Aplica funções (como o tokenizer) linha a linha via multithreading de forma nativa e cacheada.

## Formatos Suportados
Parquet, CSV, JSON, Arrow. Parquet é altamente recomendado pela compressão colunar nativa.
""",

    "docs/07-fine-tuning/fine-tuning.md": """# Fine-Tuning de LLMs

O Fine-Tuning clássico (Full Fine-Tuning) atualiza TODOS os bilhões de pesos do modelo. Isso custa milhares de dólares e exige servidores com 8x A100/H100 de 80GB de VRAM cada.

Na RTX 5060 Ti de 8GB, *Full Fine-Tuning* em modelos maiores que ~500M parâmetros é **impossível**.

## Alternativas PEFT (Parameter-Efficient Fine-Tuning)
1. **LoRA (Low-Rank Adaptation):** Congela o modelo original de 8 bilhões de parâmetros, e injeta matrizes pequenas treináveis (ex: ~10M de parâmetros). Você só treina e atualiza as matrizes novas, exigindo apenas uma fração da VRAM.
2. **QLoRA:** LoRA com Quantização. Você carrega os 8 bilhões congelados em formato 4-bit (bitsandbytes), treina as matrizinhas soltas em FP16/BF16. Isso possibilita treinar Llama 3 8B na sua RTX 5060 Ti!
""",

    "docs/11-quantization/quantization.md": """# Quantização

O segredo para rodar LLMs em máquinas de consumidor. Quantizar significa reduzir a "precisão" matemática dos números que compõem o modelo.

- **FP32:** 32 bits (4 bytes por parâmetro). Exato. Inútil para inferência, pesado.
- **FP16 / BF16:** 16 bits (2 bytes). Padrão da indústria hoje. Llama-3 8B em BF16 ocupa 16GB VRAM.
- **INT8:** 8 bits (1 byte). Llama-3 8B = ~8.5GB VRAM.
- **INT4 (NF4, GPTQ, AWQ, GGUF Q4):** 4 bits (meio byte). O "Sweet Spot". Llama-3 8B = ~5GB VRAM. Excelente preservação de inteligência. Perda na casa dos ~2% contra o FP16.

### Técnicas
- **bitsandbytes:** Padrão ouro para rodar *durante* o treinamento (QLoRA) no Hugging Face.
- **GGUF / llama.cpp:** Padrão ouro para usar o modelo como ChatGPT (inferência rápida misturando CPU e GPU).
- **AWQ / GPTQ / EXL2:** Quantização estática otimizada para GPU que roda extremamente rápido, mas não permite ser re-treinada facilmente.
""",
    
    "docs/12-rag/rag.md": """# RAG (Retrieval-Augmented Generation)

LMs "alucinam" ou inventam respostas quando não sabem. Para resolver isso em empresas, usamos RAG.

1. **Ingestão:** Pegamos 100 PDFs, quebramos em chunks (pedaços de 500 palavras).
2. **Embeddings:** Passamos os chunks por um modelo de Embeddings (ex: `all-MiniLM-L6-v2`) que converte o texto em um vetor matemático com significado semântico.
3. **Vector DB:** Guardamos esses vetores no ChromaDB, Qdrant ou FAISS.
4. **Retrieval:** O usuário pergunta "Qual a política de férias?". Transformamos a pergunta em vetor e buscamos no Vector DB os 3 chunks mais "próximos" via Similaridade de Cosseno.
5. **Geração:** Colamos os chunks na janela de contexto do Llama-3 e mandamos ele responder com base naquilo.

O modelo ganha "memória" infalível de fatos.
"""
}

# Ensure directories exist and create files
for filepath, content in docs.items():
    dir_name = os.path.dirname(filepath)
    os.makedirs(f"E:/Github Repositories/Study-Hugging-Face/{dir_name}", exist_ok=True)
    with open(f"E:/Github Repositories/Study-Hugging-Face/{filepath}", "w", encoding="utf-8") as f:
        f.write(content)

print("Scaffold documents successfully created!")
