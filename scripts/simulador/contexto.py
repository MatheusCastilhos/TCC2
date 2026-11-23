#Script que contém funções para carregar prompts e prontuários, bem como montar o prompt do sistema com base nas regras e nos dados do paciente.

import json
from pathlib import Path

# Função para carregar o conteúdo de um prompt a partir de um arquivo.
def carregar_prompt(caminho: Path) -> str:
    with open(caminho, "r", encoding="utf-8") as arquivo:
        prompt = arquivo.read()
    return prompt

# Função para carregar o prontuário do paciente a partir de um arquivo JSON.
def carregar_prontuario(caminho: Path) -> dict:
    with open(caminho, "r", encoding="utf-8") as arquivo:
        prontuario = json.load(arquivo)
    return prontuario

# Função para montar o prompt do sistema, combinando as regras da simulação e os dados do paciente.
def montar_system_prompt(regras: str, prontuario: dict) -> str:
    dados_paciente = prontuario.copy()
    dados_paciente.pop("diagnostico_referencia", None) # Remover o campo "diagnostico_referencia" do prontuário para não ser incluído no prompt do sistema.

    prontuario_json = json.dumps(dados_paciente, ensure_ascii=False, indent=2)

    return (
        f"REGRAS_DA_SIMULAÇÃO:\n{regras}\n\n"
        f"DADOS_DO_CASO:\n{prontuario_json}"
    )