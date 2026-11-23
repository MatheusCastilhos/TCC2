# Script que carrega os dados de avaliação de uma sessão de anamnese e monta as mensagens para o tutor.

import re
import json
from pathlib import Path


# Formato gravado em conversa.txt: [data e hora] papel, em uma linha própria.
CABECALHO_MENSAGEM = re.compile(
    r"^\[\d{4}-\d{2}-\d{2}T[\d:.+-]+\] "
    r"(Usuário|Paciente|Diagnóstico final do entrevistador)$",
    re.MULTILINE,
)

# Função para carregar os dados de avaliação de uma sessão de anamnese.
def carregar_dados_avaliacao(pasta_sessao: Path) -> dict | None:
    caminho_conversa = pasta_sessao / "conversa.txt"
    historico = caminho_conversa.read_text(encoding="utf-8")

    # O primeiro trecho contém o cabeçalho da sessão.
    # Depois dele, os trechos alternam entre papel e conteúdo da fala.
    partes = CABECALHO_MENSAGEM.split(historico)
    papeis = partes[1::2]
    falas = partes[2::2]

    if not papeis or papeis[-1] != "Diagnóstico final do entrevistador":
        return None

    diagnostico_final = falas[-1].strip()
    if not diagnostico_final:
        return None

    participantes = {
        "Usuário": "entrevistador",
        "Paciente": "paciente",
    }

    transcricao = [
        {
            "participante": participantes[papel],
            "fala": fala.strip(),
        }
        for papel, fala in zip(papeis, falas)
        if papel in participantes
    ]

    caminho_prontuario = pasta_sessao / "prontuario_oculto.json"
    with caminho_prontuario.open(encoding="utf-8") as arquivo:
        prontuario = json.load(arquivo)

    return {
        "prontuario_oculto": prontuario,
        "transcricao": transcricao,
        "diagnostico_final_do_entrevistador": diagnostico_final,
    }

# Função para montar as mensagens para o tutor a partir dos dados de avaliação.
def montar_mensagens_tutor(prompt_tutor: str, dados_avaliacao: dict) -> list[dict]:
    return [
        {
            "role": "system",
            "content": prompt_tutor,
        },
        {
            "role": "user",
            "content": json.dumps(dados_avaliacao, ensure_ascii=False),
        },
    ]