import json
from pathlib import Path

import ollama


PASTA_PROJETO = Path(__file__).resolve().parent
MODELO = "qwen3:4b-instruct-2507-q4_K_M"

CAMINHO_PROMPT_PACIENTE = (
    PASTA_PROJETO / "prompts" / "persona_paciente.txt"
)

CAMINHO_PRONTUARIO_TESTE = (
    PASTA_PROJETO / "dados_teste" / "daop_001.json"
)


def carregar_prompt(caminho: Path) -> str:
    with open(caminho, "r", encoding="utf-8") as arquivo:
        prompt = arquivo.read()
    return prompt


def carregar_prontuario(caminho: Path) -> dict:
    with open(caminho, "r", encoding="utf-8") as arquivo:
        prontuario = json.load(arquivo)
    return prontuario


def montar_system_prompt(regras: str, prontuario: dict) -> str:
    dados_paciente = prontuario.copy()
    dados_paciente.pop("diagnostico_referencia", None)

    prontuario_json = json.dumps(
        dados_paciente,
        ensure_ascii=False,
        indent=2
    )

    return (
        f"REGRAS_DA_SIMULAÇÃO:\n{regras}\n\n"
        f"DADOS_DO_CASO:\n{prontuario_json}"
    )


def iniciar_chat(system_prompt: str) -> None:
    mensagens = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    modelo_carregado = False

    try:
        print("Carregando o modelo...")

        ollama.chat(
            model=MODELO,
            messages=[],
            stream=False,
            keep_alive=-1
        )

        modelo_carregado = True
        print("\nChat pronto. Digite /sair para encerrar.")

        while True:
            pergunta = input("\n>>> ").strip()

            if pergunta.lower() == "/sair":
                break

            if not pergunta:
                continue

            mensagem_usuario = {
                "role": "user",
                "content": pergunta
            }

            resposta = ollama.chat(
                model=MODELO,
                messages=mensagens + [mensagem_usuario],
                stream=False,
                keep_alive=-1
            )

            texto_resposta = resposta.message.content or ""

            mensagens.append(mensagem_usuario)
            mensagens.append({
                "role": "assistant",
                "content": texto_resposta
            })

            print(f"\nPaciente: {texto_resposta}")

    except (KeyboardInterrupt, EOFError):
        print()

    except (ConnectionError, ollama.ResponseError) as erro:
        print(f"\nErro ao acessar o Ollama: {erro}")

    finally:
        if modelo_carregado:
            try:
                ollama.chat(
                    model=MODELO,
                    messages=[],
                    stream=False,
                    keep_alive=0
                )
            except (ConnectionError, ollama.ResponseError) as erro:
                print(f"\nNão foi possível descarregar o modelo: {erro}")

        print("\nConversa encerrada.")


system_prompt = montar_system_prompt(
    regras=carregar_prompt(CAMINHO_PROMPT_PACIENTE),
    prontuario=carregar_prontuario(CAMINHO_PRONTUARIO_TESTE)
)

iniciar_chat(system_prompt)