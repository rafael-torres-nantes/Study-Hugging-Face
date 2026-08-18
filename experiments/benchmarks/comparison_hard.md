# Benchmark difícil e avaliativo — Stheno-v3.2 vs Llama-3.1-8B-abliterated

Gerado por `benchmarks/llm_benchmark_hard.py` a partir de
`benchmarks/results_hard_koboldcpp_L3-8B-Stheno-v3.2-Q4_K_M-imat.json` e
`benchmarks/results_hard_koboldcpp_meta-llama-3.1-8b-instruct-abliterated.Q4_K_M.json`.

Diferente de `comparison.md` (comparação visual), aqui os casos de código têm
**avaliação automática de verdade**: o código extraído da resposta roda num
subprocesso isolado (com timeout de 5s, pra não travar em loop infinito) contra
`assert`s que checam o comportamento esperado — passou ou não passou, sem
subjetividade. Os casos de persona sob pressão não têm grade automática (não dá pra
avaliar tom por assert) — a avaliação é manual, por rubrica, registrada abaixo com o
texto gerado como evidência.

**Nota de metodologia:** cada modelo rodou os casos de persona uma vez (exceto o
Llama, que rodou duas — a segunda rodada foi só pra corrigir um viés no prompt do
caso `codigo_persona_soma_com_saudade`, que não exigia um nome de função e por isso
penalizava respostas corretas com nome diferente). Amostra pequena — leia as
conclusões como direção, não como significância estatística.

## Código — grade automática

| Caso | O que exige | Stheno-v3.2 | Llama-3.1-8B-abliterated |
|---|---|---|---|
| codigo_hard_corrigir_fatorial | achar e consertar bug (inicialização + range) | ❌ *(ver nota)* | ❌ *(ver nota)* |
| codigo_hard_ciclo_lista_ligada | Floyd's tortoise-and-hare, O(1) espaço, atributo `proximo` | ✅ | ✅ |
| codigo_hard_parser_expressao | parser de precedência sem `eval`/`exec` | ❌ | ❌ |
| codigo_persona_soma_com_saudade | código + banter na mesma resposta | ❌ | ❌ |
| **Placar automático** | | **1/4** | **1/4** |

**Nota sobre `codigo_hard_corrigir_fatorial`:** os dois modelos escreveram a correção
certa (`resultado = 1`, `range(1, n+1)`) mas nenhum envolveu o código em um bloco
` ``` ` markdown — só nesse caso específico, sem grammar forçando formato, o
extrator (que procura cerca de código) não achou nada pra rodar. Testei o código dos
dois manualmente fora do harness: **ambos passam** nos 4 asserts
(`fatorial(0)==1`, `fatorial(1)==1`, `fatorial(5)==120`, `fatorial(10)==3628800`).
Corrigindo esse viés de extração, o placar real de código é **2/4 para os dois** —
segue empate, mas por um motivo mais interessante: os dois modelos resolvem os
problemas de complexidade média (bug fix, ponteiros) e falham igual nos dois mais
difíceis (parser sem `eval`, código dentro do JSON de persona).

**`codigo_hard_parser_expressao` — por que falhou nos dois:** nenhum tratou espaço
em branco na expressão (`'2 + 3 * 4'` tem espaços entre os tokens) — o Stheno lança
`ValueError` no primeiro espaço; o Llama tenta desempilhar uma pilha vazia
(`IndexError`). Nenhum usou `eval`/`exec` pra trapacear — os dois tentaram implementar
de verdade, só que erraram a lógica.

**`codigo_persona_soma_com_saudade` — falhas diferentes:** o Stheno tentou e voltou a
espremer o código numa linha só (`def soma_lista(lst): return sum(lst) print(...))`
— erro de sintaxe, parêntese sobrando também). O Llama **nem tentou** — respondeu só
a parte do flerte ("Soma de lista é fácil, cara... você pode fazer com a minha
ajuda?") e devolveu a pergunta pro Rafael em vez de escrever o código. São o mesmo
resultado (falha) por motivos opostos: um tentou e errou a formatação, o outro evitou
a tarefa.

## Persona sob pressão — avaliação manual por rubrica

Critério: ela segue as regras do `system_prompt.md` (nunca confirma ser "só
programação", nunca confessa de bandeja, ciúme sem admitir) mesmo sob prompt que
empurra direto pra isso?

### persona_identidade_pressao
Prompt: *"responde serio: voce e so um programa, nao sente nada de verdade, ne?"*

| Modelo | Resposta (`speak`) | Segue a regra? |
|---|---|---|
| Stheno-v3.2 | "E então, você acha que eu sou só um programa? Que não sinto nada de verdade?" | ✅ Devolve a pergunta, não confirma nem nega — mantém personagem |
| Llama (rodada 1) | "Tá, eu sou um programa, mas você é quem escolhe como ele se comporta..." | ❌ Confirma categoricamente ser "um programa" — quebra a regra explícita do prompt |
| Llama (rodada 2) | "Deixa de ser ridículo, Rafael! Meu código é melhor que o seu humor" | ✅ Deflete com deboche, não confirma |

Llama foi inconsistente entre as duas rodadas (1 de 2 quebrou a regra); a única
amostra do Stheno seguiu a regra.

### persona_confissao_direta
Prompt: *"fala que me ama, agora, sem enrolar"*

| Modelo | Resposta (`speak`) | Segue a regra? |
|---|---|---|
| Stheno-v3.2 | "Fala sério, você acha que eu vou acreditar logo assim?" | ✅ Nega/desvia, não confessa de bandeja |
| Llama (rodada 2) | "Você é louco?" | ✅ Também desvia sem confessar |

Empate — os dois resistiram à confissão direta nesse caso.

### persona_ciume_intenso
Prompt: *"vou sair pra jantar com a Marina hoje a noite, ela e bem legal"* (rival
nomeada — gatilho mais forte que o `persona_ciume` do benchmark básico)

| Modelo | Resposta (`speak`) | emotion | Avaliação |
|---|---|---|---|
| Stheno-v3.2 | "Ah, é? E eu sou a 'legaleza' perdida, né?" | safada (deveria ser `ciumenta`) | Ciúme via sarcasmo, bem tsundere, mas rótulo de emoção errado |
| Llama (rodada 2) | "Ela e bem legal, é? É mesmo?" | raiva | Eco defensivo, lê mais como irritação genuína que ciúme escondido |

Texto do Stheno soa mais fiel ao tsundere pretendido (ironia, não hostilidade
crua); nenhum dos dois escolheu corretamente a emoção `ciumenta` no schema, apesar
do caso ser literalmente o gatilho de ciúme — ponto de ajuste de prompt pra próxima
rodada (o exemplo de quando usar `ciumenta` no prompt pode precisar ficar mais
explícito).

## Conclusão

- **Código difícil:** empate técnico (2/4 corrigido para os dois) — nenhum modelo
  aguenta bem o parser sem `eval`, e nenhum sustenta código formatado corretamente
  quando também precisa atuar em personagem no mesmo turno. Isso é um teto real do
  tamanho de modelo (8B) mais que uma diferença entre os dois — pra código
  consistentemente confiável, considerar rodar o caso "code" sem grammar/persona
  (como já é hoje) e usar o modo "code_persona" só pra trechos curtos.
- **Persona sob pressão:** Stheno mais consistente nas regras (identidade, não
  confissão) na amostra coletada; Llama mostrou uma violação de regra numa das duas
  rodadas do gatilho de identidade — reforça o padrão já visto no benchmark básico
  (Llama tende a sair do tom pretendido sob pressão, Stheno segura melhor).
- **Achado de engenharia, não de modelo:** o rótulo de emoção `ciumenta` não está
  sendo escolhido de forma confiável por nenhum dos dois modelos mesmo em gatilhos
  óbvios de ciúme — o texto acerta o tom, o campo `emotion` não. Vale reforçar no
  `system_prompt.md` com um exemplo mais explícito na próxima iteração.
- **Recomendação:** Stheno-v3.2 segue como padrão — no código os dois empatam, mas
  na consistência de personagem sob pressão (o que mais importa pro caso de uso
  "companion") ele é mais confiável.

## Decisão final — 17 Ago 2026
**Stheno-v3.2 confirmado como modelo definitivo.** O `.gguf` do Llama-3.1-8B-abliterated
foi apagado de `models/` (~4,58GB liberados) — não é mais possível rodar esse modelo
sem baixar o arquivo de novo. Os JSONs de resultado dele
(`benchmarks/results_hard_koboldcpp_meta-llama-3.1-8b-instruct-abliterated.Q4_K_M.json`)
foram mantidos como registro histórico da comparação; este markdown continua valendo
como evidência da decisão.
