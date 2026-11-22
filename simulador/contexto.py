import json
from pathlib import Path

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