# Quantização

O segredo para rodar LLMs em máquinas de consumidor. Quantizar significa reduzir a "precisão" matemática dos números que compõem o modelo.

- **FP32:** 32 bits (4 bytes por parâmetro). Exato. Inútil para inferência, pesado.
- **FP16 / BF16:** 16 bits (2 bytes). Padrão da indústria hoje. Llama-3 8B em BF16 ocupa 16GB VRAM.
- **INT8:** 8 bits (1 byte). Llama-3 8B = ~8.5GB VRAM.
- **INT4 (NF4, GPTQ, AWQ, GGUF Q4):** 4 bits (meio byte). O "Sweet Spot". Llama-3 8B = ~5GB VRAM. Excelente preservação de inteligência. Perda na casa dos ~2% contra o FP16.

### Técnicas
- **bitsandbytes:** Padrão ouro para rodar *durante* o treinamento (QLoRA) no Hugging Face.
- **GGUF / llama.cpp:** Padrão ouro para usar o modelo como ChatGPT (inferência rápida misturando CPU e GPU).
- **AWQ / GPTQ / EXL2:** Quantização estática otimizada para GPU que roda extremamente rápido, mas não permite ser re-treinada facilmente.
