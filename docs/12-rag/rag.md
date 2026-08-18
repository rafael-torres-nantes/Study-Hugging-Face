# RAG (Retrieval-Augmented Generation)

LMs "alucinam" ou inventam respostas quando não sabem. Para resolver isso em empresas, usamos RAG.

1. **Ingestão:** Pegamos 100 PDFs, quebramos em chunks (pedaços de 500 palavras).
2. **Embeddings:** Passamos os chunks por um modelo de Embeddings (ex: `all-MiniLM-L6-v2`) que converte o texto em um vetor matemático com significado semântico.
3. **Vector DB:** Guardamos esses vetores no ChromaDB, Qdrant ou FAISS.
4. **Retrieval:** O usuário pergunta "Qual a política de férias?". Transformamos a pergunta em vetor e buscamos no Vector DB os 3 chunks mais "próximos" via Similaridade de Cosseno.
5. **Geração:** Colamos os chunks na janela de contexto do Llama-3 e mandamos ele responder com base naquilo.

O modelo ganha "memória" infalível de fatos.
