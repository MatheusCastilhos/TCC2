# Script responsável pelo carregamento dos dados da avaliação
# e pela construção dos contextos do tutor.

import re
import json
from pathlib import Path

from scripts.simulador.contexto import montar_descricao_tutor


CABECALHO_MENSAGEM = re.compile(
    r"^\[\d{4}-\d{2}-\d{2}T[\d:.+-]+\] "
    r"(Usuário|Paciente|Diagnóstico final do entrevistador)$",
    re.MULTILINE,
)


# ============================================================
# CARREGAMENTO DOS DADOS DA SESSÃO
# ============================================================

def carregar_dados_avaliacao(pasta_sessao: Path) -> dict | None:

    caminho_conversa = pasta_sessao / "conversa.txt"

    historico = caminho_conversa.read_text(encoding="utf-8")

    partes = CABECALHO_MENSAGEM.split(historico)

    papeis = partes[1::2]
    falas = partes[2::2]

    # Verifica se o entrevistador apresentou uma conclusão.
    if not papeis or papeis[-1] != "Diagnóstico final do entrevistador":
        return None

    diagnostico_final = falas[-1].strip()

    if not diagnostico_final:
        return None

    participantes = {
        "Usuário": "entrevistador",
        "Paciente": "paciente",
    }

    # Preserva todas as falas da entrevista.
    transcricao = [
        {
            "participante": participantes[papel],
            "fala": fala.strip(),
        }
        for papel, fala in zip(papeis, falas)
        if papel in participantes
    ]

    # Verifica se existe pelo menos um turno completo.
    possui_turno_completo = any(
        anterior["participante"] == "entrevistador"
        and atual["participante"] == "paciente"
        and anterior["fala"]
        and atual["fala"]
        for anterior, atual in zip(
            transcricao,
            transcricao[1:],
        )
    )

    if not possui_turno_completo:
        return None

    caminho_prontuario = pasta_sessao / "prontuario_oculto.json"

    with caminho_prontuario.open(encoding="utf-8") as arquivo:
        prontuario = json.load(arquivo)

    return {
        "prontuario_oculto": prontuario,
        "transcricao": transcricao,
        "diagnostico_final_do_entrevistador": diagnostico_final,
    }


# ============================================================
# FORMATAÇÃO DA ENTREVISTA
# ============================================================

def formatar_entrevista(transcricao: list[dict]) -> str:

    falas = []

    for mensagem in transcricao:

        participante = mensagem["participante"].capitalize()
        fala = mensagem["fala"]

        falas.append(f"{participante}: {fala}")

    return "\n\n".join(falas)


# ============================================================
# CONSTRUÇÃO DOS CONTEXTOS DO TUTOR
# ============================================================

def montar_contextos_tutor(dados_avaliacao: dict) -> dict[str, str]:

    prontuario = dados_avaliacao["prontuario_oculto"]

    identidade = prontuario["identidade"]

    identificacao = (
        f"Paciente: {identidade['nome']} "
        f"{identidade['sobrenome']}\n"
        f"Idade: {identidade['idade']} anos"
    )

    entrevista = formatar_entrevista(
        dados_avaliacao["transcricao"]
    )

    hipotese = dados_avaliacao[
        "diagnostico_final_do_entrevistador"
    ]

    diagnostico_referencia = prontuario[
        "diagnostico_referencia"
    ]["nome"]

    descricao_prontuario = montar_descricao_tutor(
        prontuario
    )

    # Contexto compartilhado pelas etapas de avaliação
    # da anamnese e reflexão diagnóstica.
    contexto_entrevista = (
        f"IDENTIFICAÇÃO DO PACIENTE\n"
        f"{identificacao}\n\n"
        f"ENTREVISTA\n"
        f"{entrevista}"
    )

    return {
        "anamnese": contexto_entrevista,

        "reflexao": (
            f"{contexto_entrevista}\n\n"
            f"HIPÓTESE DIAGNÓSTICA DO ENTREVISTADOR\n"
            f"{hipotese}"
        ),

        "fundamentacao": (
            f"PRONTUÁRIO DO CASO SINTÉTICO\n"
            f"{descricao_prontuario}\n\n"
            f"DIAGNÓSTICO DE REFERÊNCIA\n"
            f"{diagnostico_referencia}"
        ),
    }


# ============================================================
# CONSTRUÇÃO DAS MENSAGENS PARA A LLM
# ============================================================

def montar_mensagens_tutor(prompt_tutor: str, contexto: str) -> list[dict]:

    return [
        {
            "role": "system",
            "content": prompt_tutor.strip(),
        },
        {
            "role": "user",
            "content": contexto,
        },
    ]
