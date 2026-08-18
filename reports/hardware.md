# Hardware Report

## System Overview
- **CPU**: Intel(R) Core(TM) i5-9400F CPU @ 2.90GHz
- **RAM**: 24 GB
- **OS**: Windows (WDDM)

## GPU Information
- **Model**: NVIDIA GeForce RTX 5060 Ti
- **VRAM**: 8 GB (8151 MiB total)
- **CUDA Version**: 13.3
- **Driver Version**: 610.88
- **Compute Capability**: (Assumed 8.9 for Lovelace architecture, based on 40-series/50-series equivalence)

## Storage Drives
- **C:** (System) 127 GB Total / 10.6 GB Free
- **D:** (Programas) 314 GB Total / 51.8 GB Free
- **E:** (DADOS SSD) 240 GB Total / 24.0 GB Free (Location of this repository)
- **F:** (DADOS 1 TB) 1000 GB Total / 836.8 GB Free (Used for AI caching: `F:\ai-cache`)
- **H:** (Arquivos) 685 GB Total / 148.6 GB Free
- *Note: I:\ drive was not found on the system. Models found in caches were kept in their original locations pending confirmation.*

## Python Environment
- **Python**: 3.11.9
- **Hugging Face Hub**: 1.27.0
- **Missing essential AI libraries** (in global env): `torch`, `transformers`, `accelerate`, `bitsandbytes`, `peft`, `trl`. 
  *Recommendation: Create a dedicated `.venv` in this repository to install these.*

## RTX 5060 Ti - 8GB Limits & Considerations
1. **Full Precision (FP32)**: Not recommended.
2. **Half Precision (FP16/BF16)**: Can run ~3B parameter models comfortably. 7B models will barely fit without context, likely OOM on long prompts.
3. **8-bit Quantization (INT8)**: Can run 7B models, leaving some room for context.
4. **4-bit Quantization (INT4 / QLoRA)**: Can run up to 14B models (e.g., Qwen 14B) with 4-bit quantization. Ideal for 7B/8B models for both inference and fine-tuning (QLoRA).
5. **Offloading**: For models > 14B, CPU offloading will be strictly necessary but very slow.
