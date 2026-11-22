from pathlib import Path

from simulador.chat import iniciar_chat
from simulador.contexto import (
    carregar_prompt,
    carregar_prontuario,
    montar_system_prompt,
)
from simulador.historico import criar_historico


PASTA_PROJETO = Path(__file__).resolve().parent
PASTA_REGISTROS = PASTA_PROJETO / "registros"

MODELO = "qwen3:4b-instruct-2507-q4_K_M"

CAMINHO_PROMPT_PACIENTE = (
    PASTA_PROJETO / "prompts" / "persona_paciente.txt"
)
CAMINHO_PRONTUARIO_TESTE = (
    PASTA_PROJETO / "dados_teste" / "daop_001.json"
)


def main() -> None:
    regras = carregar_prompt(CAMINHO_PROMPT_PACIENTE)
    prontuario = carregar_prontuario(CAMINHO_PRONTUARIO_TESTE)

    system_prompt = montar_system_prompt(
        regras=regras,
        prontuario=prontuario,
    )

    caminho_historico = criar_historico(
        pasta_registros=PASTA_REGISTROS,
        modelo=MODELO,
        caso=CAMINHO_PRONTUARIO_TESTE.stem,
        prontuario=prontuario,
    )

    iniciar_chat(
        system_prompt=system_prompt,
        modelo=MODELO,
        caminho_historico=caminho_historico,
    )

    print(f"Histórico salvo em: {caminho_historico}")


if __name__ == "__main__":
    main()