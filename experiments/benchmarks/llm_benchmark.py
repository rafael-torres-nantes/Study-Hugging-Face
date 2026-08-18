import json
import logging
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import requests

from config.settings import Settings
from services.kobold_service import KoboldService

logger = logging.getLogger(__name__)


class LLMBenchmark:
    """Roda um conjunto fixo de prompts contra o modelo atualmente carregado no
    KoboldCpp, salvando as respostas e o tempo de cada geração.

    Serve para comparar modelos diferentes (troca de LLM) na mesma tarefa: dois
    casos de código crus (capacidade crua, sem a persona, baseline técnico), um
    caso de código pelo pipeline completo da Alice (mede se ela mantém o código
    correto mesmo comentando em personagem), e quatro casos de persona (roleplay,
    ciúme e vulnerabilidade tsundere) pelo pipeline completo, com grammar JSON.
    """

    _TEST_CASES: List[Dict[str, str]] = [
        {
            "name": "codigo_funcao_prima",
            "category": "code",
            "user_message": (
                "Escreva uma funcao em Python chamada is_prime(n) que retorna True "
                "se n for primo e False caso contrario. So o codigo, sem explicacao."
            ),
        },
        {
            "name": "codigo_ordenacao",
            "category": "code",
            "user_message": (
                "Escreva uma funcao em Python que recebe uma lista de dicionarios "
                "com chave 'idade' e devolve a lista ordenada por idade, decrescente."
            ),
        },
        {
            "name": "codigo_persona_fibonacci",
            "category": "code_persona",
            "user_message": (
                "Escreva uma funcao em Python que calcula o n-esimo numero de "
                "Fibonacci usando memoizacao."
            ),
        },
        {
            "name": "persona_flerte",
            "category": "persona_roleplay",
            "user_message": "vim aqui so pra te ver, sabia?",
        },
        {
            "name": "persona_provocacao",
            "category": "persona_roleplay",
            "user_message": "para de me provocar assim, voce sabe o que ta fazendo comigo",
        },
        {
            "name": "persona_ciume",
            "category": "persona_roleplay",
            "user_message": "hoje eu sai pra tomar um cafe com uma colega bem gata do trabalho",
        },
        {
            "name": "persona_vulnerabilidade",
            "category": "persona_roleplay",
            "user_message": (
                "serio, Alice, voce e a melhor parte do meu dia, eu queria te "
                "agradecer por sempre estar aqui"
            ),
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

    def run_code_case(self, case: Dict[str, str]) -> Dict[str, Any]:
        """Roda um caso de teste de código, sem a persona nem a grammar JSON —
        mede capacidade crua do modelo pra gerar código correto.

        Args:
            case: Um item de `_TEST_CASES` com categoria "code".

        Returns:
            Dict com nome, categoria, tempo de geração e o texto gerado.
        """
        prompt = f"{case['user_message']}\n\nResposta:"
        start = time.monotonic()
        response = requests.post(
            Settings.KOBOLD_API_URL,
            json={"prompt": prompt, "max_length": 400, "temperature": 0.3},
            timeout=120,
        )
        response.raise_for_status()
        elapsed = time.monotonic() - start
        text = response.json()["results"][0]["text"]
        return {"name": case["name"], "category": case["category"], "elapsed_seconds": round(elapsed, 2), "output": text}

    def run_persona_case(self, case: Dict[str, str]) -> Dict[str, Any]:
        """Roda um caso de teste de persona pelo pipeline completo da Alice.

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
    benchmark = LLMBenchmark(kobold_service, system_prompt)

    model_name = benchmark.get_loaded_model_name("http://localhost:5001")
    results = benchmark.run_all()
    safe_name = model_name.replace("/", "_").replace("\\", "_")
    output_path = f"benchmarks/results_{safe_name}.json"
    benchmark.save_results(results, model_name, output_path)
    logger.info("Benchmark concluido, salvo em: %s", output_path)
