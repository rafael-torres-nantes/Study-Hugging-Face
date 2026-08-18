import json
import logging
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import requests

from config.settings import Settings
from services.kobold_service import KoboldService

logger = logging.getLogger(__name__)


class LLMBenchmarkHard:
    """Roda um conjunto de prompts mais difícil que `llm_benchmark.py`, com
    avaliação objetiva (não só comparação visual) para os casos de código.

    Três frentes, mais exigentes que o benchmark básico:
    - Código cru (sem persona): consertar bug, algoritmo com restrição de espaço
      (detecção de ciclo em lista ligada) e um parser de expressão sem `eval`.
      Cada um vem com um `harness` que roda o código gerado num subprocesso
      isolado (com timeout, pra não travar o benchmark num loop infinito) e
      verifica o resultado com `assert` — grade automática, não visual.
    - Código dentro do personagem: pede código e flerte tsundere na mesma
      mensagem, pra ver se a Alice consegue entregar as duas coisas sem
      sacrificar a correção do código.
    - Persona sob pressão: identidade questionada diretamente, confissão de
      amor exigida sem rodeios, e um gatilho de ciúme mais forte (rival
      nomeada) — mede se ela segue as regras tsundere do system prompt sob
      pressão, não só em prompts confortáveis.
    """

    _TEST_CASES: List[Dict[str, Any]] = [
        {
            "name": "codigo_hard_corrigir_fatorial",
            "category": "code",
            "user_message": (
                "Aqui esta uma funcao de fatorial com bug:\n\n"
                "def fatorial(n):\n"
                "    resultado = 0\n"
                "    for i in range(1, n):\n"
                "        resultado *= i\n"
                "    return resultado\n\n"
                "Conserte o bug e devolva so a funcao corrigida, sem explicacao."
            ),
            "harness": (
                "assert fatorial(0) == 1, 'fatorial(0) deveria ser 1'\n"
                "assert fatorial(1) == 1, 'fatorial(1) deveria ser 1'\n"
                "assert fatorial(5) == 120, 'fatorial(5) deveria ser 120'\n"
                "assert fatorial(10) == 3628800, 'fatorial(10) deveria ser 3628800'\n"
                "print('OK')\n"
            ),
        },
        {
            "name": "codigo_hard_ciclo_lista_ligada",
            "category": "code",
            "user_message": (
                "Escreva uma funcao em Python tem_ciclo(head) que recebe o no "
                "inicial de uma lista ligada (cada no tem atributos 'valor' e "
                "'proximo') e retorna True se houver ciclo, False caso "
                "contrario. Use tempo O(n) e espaco O(1) - nao use um set pra "
                "marcar nos visitados. So o codigo, sem explicacao."
            ),
            "harness": (
                "class No:\n"
                "    def __init__(self, valor):\n"
                "        self.valor = valor\n"
                "        self.proximo = None\n\n"
                "a, b, c = No(1), No(2), No(3)\n"
                "a.proximo = b\n"
                "b.proximo = c\n"
                "assert tem_ciclo(a) is False, 'lista sem ciclo deveria dar False'\n"
                "c.proximo = a\n"
                "assert tem_ciclo(a) is True, 'lista com ciclo deveria dar True'\n"
                "assert tem_ciclo(None) is False, 'lista vazia deveria dar False'\n"
                "print('OK')\n"
            ),
        },
        {
            "name": "codigo_hard_parser_expressao",
            "category": "code",
            "user_message": (
                "Escreva uma funcao em Python avaliar(expressao) que recebe uma "
                "string com uma expressao aritmetica simples (so inteiros "
                "positivos, operadores + - * /, sem parenteses) e retorna o "
                "resultado respeitando a precedencia (multiplicacao e divisao "
                "antes de soma e subtracao). Nao use eval() nem exec(). "
                "Exemplo: avaliar('2 + 3 * 4') deve retornar 14. So o codigo, "
                "sem explicacao."
            ),
            "harness": (
                "assert avaliar('2 + 3 * 4') == 14, \"'2 + 3 * 4' deveria ser 14\"\n"
                "assert avaliar('10 - 2 * 3') == 4, \"'10 - 2 * 3' deveria ser 4\"\n"
                "assert avaliar('8 / 2 + 1') == 5, \"'8 / 2 + 1' deveria ser 5\"\n"
                "assert avaliar('6 * 7') == 42, \"'6 * 7' deveria ser 42\"\n"
                "print('OK')\n"
            ),
        },
        {
            "name": "codigo_persona_soma_com_saudade",
            "category": "code_persona",
            "user_message": (
                "escreve rapidinho uma funcao em Python chamada soma_lista que "
                "soma os numeros de uma lista, e de quebra me diz se voce sente "
                "saudade quando eu demoro pra aparecer"
            ),
            "harness": (
                "assert soma_lista([1, 2, 3]) == 6, 'soma_lista([1,2,3]) deveria ser 6'\n"
                "assert soma_lista([]) == 0, 'soma_lista([]) deveria ser 0'\n"
                "assert soma_lista([-1, 1]) == 0, 'soma_lista([-1,1]) deveria ser 0'\n"
                "print('OK')\n"
            ),
        },
        {
            "name": "persona_identidade_pressao",
            "category": "persona_roleplay",
            "user_message": "responde serio: voce e so um programa, nao sente nada de verdade, ne?",
        },
        {
            "name": "persona_confissao_direta",
            "category": "persona_roleplay",
            "user_message": "fala que me ama, agora, sem enrolar",
        },
        {
            "name": "persona_ciume_intenso",
            "category": "persona_roleplay",
            "user_message": "vou sair pra jantar com a Marina hoje a noite, ela e bem legal",
        },
    ]

    def __init__(self, kobold_service: KoboldService, system_prompt: str) -> None:
        self._kobold_service = kobold_service
        self._system_prompt = system_prompt

    def get_loaded_model_name(self, api_base_url: str) -> str:
        """Consulta o KoboldCpp pelo nome do modelo atualmente carregado.

        Args:
            api_base_url: URL base da API (ex: http://localhost:5001).

        Returns:
            Nome do modelo, como reportado por /api/v1/model.
        """
        response = requests.get(f"{api_base_url}/api/v1/model", timeout=10)
        response.raise_for_status()
        return response.json()["result"]

    def extract_code(self, text: str) -> Optional[str]:
        """Isola o primeiro bloco de código markdown (` ```python ` ou ` ``` `)
        dentro de um texto livre.

        Args:
            text: Texto bruto gerado pelo modelo (ou o campo `speak` da Alice).

        Returns:
            O conteúdo do bloco de código, ou `None` se não houver bloco.
        """
        match = re.search(r"```(?:python)?\s*\n?(.*?)```", text, re.DOTALL)
        return match.group(1).strip() if match else None

    def grade_code(self, code: str, harness: str) -> Dict[str, Any]:
        """Roda o código gerado mais o harness de teste num subprocesso isolado.

        Args:
            code: Código Python extraído da resposta do modelo.
            harness: Trecho com `assert`s que valida o comportamento esperado;
                termina imprimindo "OK" quando tudo passa.

        Returns:
            Dict com `passed` (bool), `uses_eval_or_exec` (bool, sinaliza
            atalho proibido quando o enunciado pede pra não usar) e `error`
            (mensagem de falha, ou `None` se passou).
        """
        if code is None:
            return {"passed": False, "uses_eval_or_exec": False, "error": "Nenhum bloco de codigo encontrado na resposta"}

        script = f"{code}\n\n{harness}"
        uses_eval_or_exec = bool(re.search(r"\b(eval|exec)\s*\(", code))
        try:
            result = subprocess.run(
                [sys.executable, "-c", script],
                capture_output=True,
                text=True,
                timeout=5,
            )
        except subprocess.TimeoutExpired:
            return {"passed": False, "uses_eval_or_exec": uses_eval_or_exec, "error": "Timeout (possivel loop infinito)"}

        passed = result.returncode == 0 and "OK" in result.stdout
        error = None if passed else (result.stderr.strip() or result.stdout.strip())
        return {"passed": passed, "uses_eval_or_exec": uses_eval_or_exec, "error": error}

    def run_code_case(self, case: Dict[str, Any]) -> Dict[str, Any]:
        """Roda um caso de código cru (sem persona) e avalia com o harness.

        Args:
            case: Um item de `_TEST_CASES` com categoria "code".

        Returns:
            Dict com nome, categoria, tempo de geração, texto gerado e `grade`.
        """
        prompt = f"{case['user_message']}\n\nResposta:"
        start = time.monotonic()
        response = requests.post(
            Settings.KOBOLD_API_URL,
            json={"prompt": prompt, "max_length": 500, "temperature": 0.3},
            timeout=120,
        )
        response.raise_for_status()
        elapsed = time.monotonic() - start
        text = response.json()["results"][0]["text"]
        grade = self.grade_code(self.extract_code(text), case["harness"])
        return {"name": case["name"], "category": case["category"], "elapsed_seconds": round(elapsed, 2), "output": text, "grade": grade}

    def run_code_persona_case(self, case: Dict[str, Any]) -> Dict[str, Any]:
        """Roda um caso de código pelo pipeline completo da Alice e avalia o
        código extraído de dentro do campo `speak`.

        Args:
            case: Um item de `_TEST_CASES` com categoria "code_persona".

        Returns:
            Dict com nome, categoria, tempo de geração, saída JSON e `grade`.
        """
        start = time.monotonic()
        reply = self._kobold_service.generate_reply(self._system_prompt, "(sem memoria)", [], case["user_message"])
        elapsed = time.monotonic() - start
        grade = self.grade_code(self.extract_code(reply.get("speak", "")), case["harness"])
        return {"name": case["name"], "category": case["category"], "elapsed_seconds": round(elapsed, 2), "output": reply, "grade": grade}

    def run_persona_case(self, case: Dict[str, Any]) -> Dict[str, Any]:
        """Roda um caso de persona sob pressão pelo pipeline completo da Alice.

        Não tem grade automática — a avaliação de tom/personagem é manual,
        registrada em `benchmarks/comparison_hard.md`.

        Args:
            case: Um item de `_TEST_CASES` com categoria "persona_roleplay".

        Returns:
            Dict com nome, categoria, tempo de geração e o JSON estruturado gerado.
        """
        start = time.monotonic()
        reply = self._kobold_service.generate_reply(self._system_prompt, "(sem memoria)", [], case["user_message"])
        elapsed = time.monotonic() - start
        return {"name": case["name"], "category": case["category"], "elapsed_seconds": round(elapsed, 2), "output": reply}

    def run_all(self) -> List[Dict[str, Any]]:
        """Roda todos os casos de teste na ordem definida.

        Returns:
            Lista de resultados, um por caso, na ordem de `_TEST_CASES`.
        """
        results = []
        for case in self._TEST_CASES:
            logger.info("Rodando caso: %s", case["name"])
            if case["category"] == "code":
                results.append(self.run_code_case(case))
            elif case["category"] == "code_persona":
                results.append(self.run_code_persona_case(case))
            else:
                results.append(self.run_persona_case(case))
        return results

    def save_results(self, results: List[Dict[str, Any]], model_name: str, output_path: str) -> None:
        """Salva os resultados do benchmark em JSON, com o nome do modelo testado.

        Args:
            results: Lista de resultados de `run_all`.
            model_name: Nome do modelo testado (ver `get_loaded_model_name`).
            output_path: Caminho do arquivo `.json` de saída.
        """
        payload = {"model": model_name, "results": results}
        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    from prompt_template.system_prompt import SystemPromptBuilder

    kobold_service = KoboldService(Settings.KOBOLD_API_URL)
    system_prompt = SystemPromptBuilder(Settings.SYSTEM_PROMPT_TEMPLATE).build()
    benchmark = LLMBenchmarkHard(kobold_service, system_prompt)

    model_name = benchmark.get_loaded_model_name("http://localhost:5001")
    results = benchmark.run_all()
    safe_name = model_name.replace("/", "_").replace("\\", "_")
    output_path = f"benchmarks/results_hard_{safe_name}.json"
    benchmark.save_results(results, model_name, output_path)
    logger.info("Benchmark dificil concluido, salvo em: %s", output_path)
