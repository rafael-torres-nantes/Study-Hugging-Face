import os

codes = {
    "experiments/inference/requirements.txt": "transformers\ntorch\naccelerate\nbitsandbytes\n",
    "experiments/inference/run_inference_4bit.py": """import torch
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
""",
    "experiments/qlora/qlora_setup.py": """# Este script demonstra como preparar o modelo para o QLoRA
from peft import prepare_model_for_kbit_training, LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, BitsAndBytesConfig
import torch

quant_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True
)

model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-3B", quantization_config=quant_config, device_map="auto")
model.gradient_checkpointing_enable() # Salva VRAM na 5060 Ti!
model = prepare_model_for_kbit_training(model)

config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(model, config)
model.print_trainable_parameters()
"""
}

for filepath, content in codes.items():
    dir_name = os.path.dirname(filepath)
    os.makedirs(f"E:/Github Repositories/Study-Hugging-Face/{dir_name}", exist_ok=True)
    with open(f"E:/Github Repositories/Study-Hugging-Face/{filepath}", "w", encoding="utf-8") as f:
        f.write(content)

print("Experiments scaffolded!")
