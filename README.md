# Study-Hugging-Face

Um laboratório avançado de estudos práticos e caso técnico aprofundado sobre o ecossistema Hugging Face, desenvolvido para funcionar como base de conhecimento, ambiente de experimentação de IA (Fine-Tuning, RAG, Treinamento) e guia de otimização local para a **NVIDIA RTX 5060 Ti (8GB VRAM)**.

## 🎯 Objetivo do Projeto
Este projeto serve como uma enciclopédia interativa:
- "Qual modelo devo usar?"
- "Qual quantização devo escolher?"
- "Como faço Fine-Tuning e RAG na minha RTX 5060 Ti?"
- "Como descubro, avalio e processo Datasets?"

Tudo aqui foi desenhado respeitando as limitações de **8GB de VRAM**, 24GB de RAM, e o hardware base de um Intel i5-9400F, prezando por precisão técnica, reprodutibilidade e segurança.

## 🚀 Como Começar
Recomenda-se criar um ambiente virtual na raiz do projeto e instalar as dependências necessárias:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install transformers datasets huggingface_hub accelerate bitsandbytes peft trl
```

## 🗂️ Arquitetura do Estudo
- `docs/`: A base de conhecimento teórica detalhando cada conceito (Model Hub, Datasets, Tokenização, Quantização, etc).
- `models/` e `datasets/`: Inventário e cache de metadados dos modelos testados/encontrados localmente.
- `experiments/`: Laboratório contendo códigos independentes para Inferência, QLoRA, Embeddings, RAG, etc.
- `scripts/`: Automações de benchmark, limpeza, e geração de relatórios de hardware.
- `notebooks/`: Protótipos iterativos (Jupyter).
- `reports/`: Relatórios dinâmicos de inventário de hardware e modelos.

## 🗺️ Roadmap de Estudos
### Level 1 — Fundamentals
- Hugging Face Hub, Models, Datasets, Transformers
### Level 2 — Inference
- pipelines, tokenizers, quantization, local inference
### Level 3 — RAG
- embeddings, vector database, retrieval, reranking
### Level 4 — Fine-Tuning
- PEFT, LoRA, QLoRA
### Level 5 — Advanced
- TRL, preference optimization, evaluation, distributed training
### Level 6 — Production
- deployment, optimization, reproducibility

---
*Status de Execução e Automação: Este laboratório foi inicializado como parte do super prompt. Arquivos estão sendo gerados continuamente.*
