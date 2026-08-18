# Datasets e Pipeline de Dados

A biblioteca `datasets` da Hugging Face revolucionou o treinamento em PyTorch ao usar **Apache Arrow**, um formato em memória que evita estourar a RAM, carregando apenas a página de dados necessária.

## Features
- **Streaming (`streaming=True`):** Não baixa o dataset inteiro. Lê pedaço por pedaço da internet. Excelente para testar antes de rodar num dataset de 2 TB (como The Pile).
- **Splits:** Separação canônica em `train`, `validation` e `test`.
- **Preprocessamento com `.map()`:** Aplica funções (como o tokenizer) linha a linha via multithreading de forma nativa e cacheada.

## Formatos Suportados
Parquet, CSV, JSON, Arrow. Parquet é altamente recomendado pela compressão colunar nativa.
