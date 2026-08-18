# Fine-Tuning de LLMs

O Fine-Tuning clássico (Full Fine-Tuning) atualiza TODOS os bilhões de pesos do modelo. Isso custa milhares de dólares e exige servidores com 8x A100/H100 de 80GB de VRAM cada.

Na RTX 5060 Ti de 8GB, *Full Fine-Tuning* em modelos maiores que ~500M parâmetros é **impossível**.

## Alternativas PEFT (Parameter-Efficient Fine-Tuning)
1. **LoRA (Low-Rank Adaptation):** Congela o modelo original de 8 bilhões de parâmetros, e injeta matrizes pequenas treináveis (ex: ~10M de parâmetros). Você só treina e atualiza as matrizes novas, exigindo apenas uma fração da VRAM.
2. **QLoRA:** LoRA com Quantização. Você carrega os 8 bilhões congelados em formato 4-bit (bitsandbytes), treina as matrizinhas soltas em FP16/BF16. Isso possibilita treinar Llama 3 8B na sua RTX 5060 Ti!
