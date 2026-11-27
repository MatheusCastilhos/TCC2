# Script para carregar os dados da sessão de avaliação, formatar a entrevista e montar o contexto do tutor.

import re
import json
from pathlib import Path

from scripts.simulador.contexto import montar_descricao_tutor


# Formato dos cabeçalhos registrados no arquivo conversa.txt.
CABECALHO_MENSAGEM = re.compile(
    r"^\[\d{4}-\d{2}-\d{2}T[\d:.+-]+\] "
    r"(Usuário|Paciente|Diagnóstico final do entrevistador)$",
    re.MULTILINE,
)


# ============================================================
# CARREGAMENTO DOS DADOS DA SESSÃO
# ============================================================

# Função para carregar os dados da sessão de avaliação.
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

    # Verifica se existe pelo menos um turno completo de entrevista.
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

    # Numera os turnos da entrevista.
    turno = 0

    for mensagem in transcricao:

        if mensagem["participante"] == "entrevistador":
            turno += 1

        mensagem["turno"] = turno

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

# Formata a entrevista distinguindo as perguntas das respostas.
def formatar_entrevista(
    transcricao: list[dict],
    diagnostico_final: str,
) -> str:

    falas = []

    for mensagem in transcricao:

        turno = mensagem["turno"]
        participante = mensagem["participante"]
        fala = mensagem["fala"]

        if participante == "entrevistador":

            falas.append(
                f"TURNO_PERGUNTA {turno} — ENTREVISTADOR\n"
                f"{fala}"
            )

        elif participante == "paciente":

            falas.append(
                f"TURNO_RESPOSTA {turno} — PACIENTE\n"
                f"{fala}"
            )

    falas.append(
        "DIAGNÓSTICO FINAL DO ENTREVISTADOR\n"
        + diagnostico_final
    )

    return "\n\n".join(falas)


# ============================================================
# CONSTRUÇÃO DO CONTEXTO DO TUTOR
# ============================================================

# Monta o contexto com o prontuário oculto, a referência e a entrevista.
def montar_contexto_tutor(dados_avaliacao: dict) -> str:

    prontuario = dados_avaliacao["prontuario_oculto"]

    descricao = montar_descricao_tutor(prontuario)

    diagnostico_referencia = prontuario["diagnostico_referencia"]["nome"]

    entrevista = formatar_entrevista(
        transcricao=dados_avaliacao["transcricao"],
        diagnostico_final=dados_avaliacao[
            "diagnostico_final_do_entrevistador"
        ],
    )

    return (
        f"PRONTUÁRIO OCULTO DO PACIENTE\n"
        f"{descricao}\n\n"
        f"DIAGNÓSTICO DE REFERÊNCIA\n"
        f"{diagnostico_referencia}\n\n"
        f"ENTREVISTA NA ÍNTEGRA\n"
        f"{entrevista}"
    )


# ============================================================
# CONSTRUÇÃO DAS MENSAGENS PARA A LLM
# ============================================================

# Monta as mensagens enviadas ao tutor socrático.
def montar_mensagens_tutor(
    prompt_tutor: str,
    dados_avaliacao: dict,
) -> list[dict]:

    return [
        {
            "role": "system",
            "content": prompt_tutor.strip(),
        },
        {
            "role": "user",
            "content": montar_contexto_tutor(
                dados_avaliacao
            ),
        },
    ]