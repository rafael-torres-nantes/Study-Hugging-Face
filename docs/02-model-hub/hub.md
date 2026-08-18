# Model Hub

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
