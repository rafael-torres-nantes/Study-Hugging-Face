import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

# Exemplo de carregamento de modelo grande em 4-bit na RTX 5060 Ti
model_id = "Qwen/Qwen2.5-7B-Instruct"

quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
)

print("Carregando o tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(model_id)

print("Carregando o modelo (isso pode demorar e vai ocupar ~5GB de VRAM)...")
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    device_map="auto",
    quantization_config=quantization_config
)

prompt = "Qual a vantagem de usar quantização NF4 em uma RTX 5060 Ti?"
inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

print("Gerando resposta...")
outputs = model.generate(**inputs, max_new_tokens=100)
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
