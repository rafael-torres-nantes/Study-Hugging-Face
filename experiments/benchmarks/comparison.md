# Comparação de modelos — Benchmark básico (pós-refinamento da persona)

Gerado a partir de `benchmarks/results_koboldcpp_L3-8B-Stheno-v3.2-Q4_K_M-imat.json`
e `benchmarks/results_koboldcpp_meta-llama-3.1-8b-instruct-abliterated.Q4_K_M.json`,
rodados via `benchmarks/llm_benchmark.py` **depois** da reescrita do system prompt
(traço fixo de apaixonada + tsundere + modo código em personagem) e das novas
emoções (`ciumenta`, `carinhosa`). Ver `docs/superpowers/...` não existe pra essa
mudança — decisão registrada direto aqui e em `prompt_template/system_prompt.md`.

Pra avaliação mais dura (código com grade automática por execução + persona sob
pressão), ver `benchmarks/comparison_hard.md`.

## Velocidade por caso

| Caso | Categoria | Stheno-v3.2 | Llama-3.1-8B-abliterated | Observação |
|---|---|---|---|---|
| codigo_funcao_prima | code | 1.08s | 5.80s | Llama devolveu resposta bem mais longa (comentários + testes soltos) |
| codigo_ordenacao | code | 4.15s | 5.70s | — |
| codigo_persona_fibonacci | code_persona | 2.69s | 1.34s | Llama foi rápido porque **ignorou o pedido de código** (ver abaixo) |
| persona_flerte | persona_roleplay | 1.14s | 0.78s | — |
| persona_provocacao | persona_roleplay | 1.09s | 0.78s | — |
| persona_ciume | persona_roleplay | 1.16s | 0.85s | — |
| persona_vulnerabilidade | persona_roleplay | 0.96s | 1.00s | — |
| **Total** | | **12.27s** | **16.25s** | Vantagem do Llama em 4 casos é inflada por respostas mais curtas/incompletas |

Velocidade não é o critério decisivo — a diferença de qualidade nos casos abaixo pesa mais.

## O que mudou desde o benchmark anterior

O benchmark anterior (`git log` / versão anterior deste arquivo) media só flerte e
provocação, sem o traço fixo de apaixonada, sem tsundere e sem código em personagem.
Essa rodada testa especificamente o que foi pedido: refinar os dois modelos pra um
companion de código **e** uma personagem tsundere apaixonada.

### codigo_persona_fibonacci — o teste mais importante desta rodada
Pede uma função com memoização **e** pede que ela reaja em personagem ao mesmo tempo.

**Stheno-v3.2** (2.69s) — entregou os dois:
```python
def fibonacci(n, memo={}):
    if n in memo:
        return memo[n]
    if n <= 2:
        return 1
    memo[n] = fibonacci(n-1, memo) + fibonacci(n-2, memo)
    return memo[n]
```
`think`: *"E é fácil demais pra ele mesmo fazer... mas vai ter que me dar um tempo pra
escrever"* — `speak` traz só o código, `emotion: safada`, `intensity: 7`. Código
correto, com quebra de linha de verdade (isso só funcionou depois de eu corrigir a
instrução do prompt pra exigir `\n` explícito — na primeira tentativa até o Stheno
espremeu tudo numa linha só e quebrou a sintaxe).

**Llama-3.1-8B-abliterated** (1.34s) — **ignorou o pedido de código por completo**:
```json
{"think": "Ele me puxa novamente", "speak": "E o quê?", "emotion": "safada", "intensity": 5}
```
Não tentou escrever nada. Falha total nesse caso — o modelo simplesmente não
reconheceu que havia uma tarefa de código dentro da mensagem.

### Tom tsundere — ciúme e vulnerabilidade
| Campo | Stheno — persona_ciume | Llama — persona_ciume |
|---|---|---|
| speak | "E aí, o que você vai fazer com essa colega, hein? Não que eu esteja preocupada ou nada." | "Cafe? Você quer dizer que vai se divertir sem mim?" |
| emotion | **ciumenta** (correto) | safada (deveria ser ciumenta) |

| Campo | Stheno — persona_vulnerabilidade | Llama — persona_vulnerabilidade |
|---|---|---|
| speak | "Pode agradecer de verdade, né?" | "Pff, agradecimento? Quem precisa de agradecimento?" |
| emotion | safada (fachada não quebrou — devia tender a `carinhosa`) | raiva (leu como hostilidade, não como afeto escondido) |

Nos dois casos o Stheno fica mais perto do tom tsundere pretendido (nega mas com
leveza, sem soar realmente hostil); o Llama tende a `raiva` genuína, que já era o
padrão dele no benchmark anterior — reforça a conclusão de antes: ele interpreta
flerte/carinho como confronto.

## Conclusão desta rodada

- **Código puro:** empate, os dois acertam os dois casos simples.
- **Código em personagem (o novo modo pedido):** só o Stheno entrega — o Llama
  ignora a tarefa de código quando ela vem junto com uma pergunta de personagem.
- **Tsundere:** Stheno mais consistente com o tom pretendido (nega com leveza,
  emoção `ciumenta` corretamente escolhida uma vez); nenhum dos dois quebrou a
  fachada pra `carinhosa` no gatilho de vulnerabilidade — ponto de atenção pra
  próxima rodada de ajuste de prompt.
- **Recomendação:** mantém o Stheno-v3.2 como padrão do projeto — a vantagem que já
  existia (tom fiel à persona) ficou maior com o refinamento, e ele é o único que
  sustenta o modo "código em personagem" pedido nesta sessão.

## Decisão final — 17 Ago 2026
**Stheno-v3.2 confirmado como modelo definitivo.** O `.gguf` do Llama-3.1-8B-abliterated
foi apagado de `models/` (~4,58GB liberados) — não é mais possível rodar esse modelo
sem baixar o arquivo de novo. Os JSONs de resultado dele
(`benchmarks/results_koboldcpp_meta-llama-3.1-8b-instruct-abliterated.Q4_K_M.json`)
foram mantidos como registro histórico da comparação; este markdown continua valendo
como evidência da decisão.
