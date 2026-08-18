# Otimizando para a NVIDIA RTX 5060 Ti

A RTX 5060 Ti é uma placa excelente para entry-level AI, possuindo suporte às instruções modernas da arquitetura Ada/Lovelace (como FP8 e núcleos tensores avançados), mas possui uma limitação severa para modelos de linguagem grandes: **8 GB de VRAM**.

Esta documentação foi elaborada testando na máquina local (`Intel i5-9400F, 24GB RAM, RTX 5060 Ti 8GB`).

## O Desafio dos 8GB de VRAM
O tamanho de um modelo de linguagem em VRAM depende do número de parâmetros e da precisão (dtype) em que são carregados. Além dos pesos do modelo, a placa precisa acomodar:
1. **KV Cache**: Memória que cresce junto com o tamanho do contexto da conversa.
2. **Activation Memory**: Usada durante a geração de tokens.
3. **Overhead CUDA / Pytorch**: Cerca de 500MB a 1GB são reservados pelo sistema e pelo framework Pytorch.
4. **Estados do Otimizador / Gradientes (Fine-Tuning)**: Podem triplicar ou quadruplicar o consumo de VRAM de um modelo base.

Para não tomar Out Of Memory (OOM), é **crucial usar quantização**.

## Quais modelos rodam na 5060 Ti?

- **Roda com folga (Inferência & Fine-Tuning):** Modelos até 3B parâmetros (ex: Qwen 2.5 1.5B/3B, Llama 3.2 1B/3B).
- **Roda com limitações (Apenas Inferência e QLoRA):** Modelos de 7B e 8B parâmetros (ex: Llama-3 8B, Mistral 7B). Precisam necessariamente de 4-bit (INT4 / NF4) para caber contexto.
- **Roda "espremido" (Apenas Inferência):** Modelos de 14B (ex: Qwen 14B) em GGUF/AWQ de 4-bit ou menos, exigindo CPU offloading leve.
- **Inviável:** Modelos acima de 14B (30B, 70B). Eles usarão a RAM do sistema quase que inteiramente, com CPU offloading, resultando em menos de 1 token/segundo na inferência (basicamente inútil para uso interativo no i5-9400F).

## Tabela de Consumo Estimado e Recomendações

| Model Size | FP16 / BF16 (16-bit) | INT8 (8-bit) | INT4 (4-bit) | QLoRA (Fine-Tuning) | Recomendação 5060 Ti |
| ---------- | -------------------- | ------------ | ------------ | ------------------- | -------------------- |
| **1B / 1.5B** | ~3 GB | ~1.5 GB | ~0.8 GB | ~4 GB | Excelente para FP16 ou LoRA 16-bit. |
| **3B** | ~6 GB | ~3.5 GB | ~2.0 GB | ~6 GB | Ótimo para inferência FP16 ou QLoRA 4-bit. |
| **7B / 8B** | ~14-16 GB ❌ | ~7.5 GB ⚠️ | ~4.5 GB ✅ | ~7.5 GB ✅ | Uso OBRIGATÓRIO de INT4/GGUF/AWQ para inferência. QLoRA viável limitando batch_size e contexto. |
| **14B** | ~28 GB ❌ | ~15 GB ❌ | ~8 GB ⚠️ | ~12 GB ❌ | Inferência EXIGE INT4. CPU Offload quase certo. Fine-Tuning inviável. |
| **32B+** | Inviável | Inviável | Inviável | Inviável | Evitar (a não ser via API cloud). |

### Legenda
- ❌ OOM garantido.
- ⚠️ Limite da placa, pode falhar dependendo do tamanho da janela de contexto.
- ✅ Roda perfeitamente.

## Estratégias e Boas Práticas

### Inferência
1. **Formatos GGUF (Llama.cpp):** Para rodar localmente no dia-a-dia, a ferramenta `llama.cpp` e o formato `.gguf` são os mais eficientes em uso de VRAM (usando `Q4_K_M`).
2. **AWQ / GPTQ:** Para inferência mais rápida em python/transformers, procure os repositórios oficiais quantizados (ex: `-AWQ` ou `-GPTQ`). Eles rodam super rápido na 5060 Ti usando vLLM ou Hugging Face Transformers.
3. **Flash Attention 2:** O chip Lovelace suporta Flash Attention! Instale e ative `attn_implementation="flash_attention_2"` no PyTorch. Isso reduz o KV Cache substancialmente e acelera tudo.

### RAG (Retrieval-Augmented Generation)
1. **Use Embeddings pequenos na CPU ou GPU:** Modelos como `bge-small-en-v1.5` ou `all-MiniLM-L6-v2` consomem < 500MB de VRAM. É melhor carregá-los e deixá-los na memória, reservando o resto dos 8GB para o modelo Gerador.
2. **Reduza o `max_new_tokens` e `max_context`:** Em RAG, injetamos muito contexto via prompt. Se o KV Cache encher, a VRAM estoura. O Llama-3 8B suporta 8k tokens nativamente, o que em INT4 ainda engolirá +2GB de VRAM se o contexto encher. Mantenha os chunks curtos.

### Fine-Tuning (QLoRA)
1. Não tente fazer Full Fine-Tuning em nada maior do que 500M de parâmetros.
2. Para treinar um Llama 3 8B, use `bitsandbytes` em modo NF4 (`load_in_4bit=True`).
3. Adicione `gradient_checkpointing=True`. Isso salva VRAM sacrificando ~20% de velocidade computacional (recalcula ativações em vez de salvá-las).
4. Use Batch Size 1, com `gradient_accumulation_steps=4` ou `8` para simular batches maiores.
5. `paged_adamw_8bit` como otimizador, para colocar os estados na memória paginada da CPU quando a GPU sufocar.
