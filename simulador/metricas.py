import csv
from datetime import datetime
from math import isfinite
from pathlib import Path

from ollama import ChatResponse

from simulador.hardware import CAMPOS_HARDWARE


CAMPOS_CSV = [
    "sessao",
    "horario",
    "modelo",
    "etapa",
    "turno",
    "status",
    "duracao_cliente_s",
    "tokens_entrada",
    "tokens_saida",
    "duracao_processamento_entrada_s",
    "duracao_geracao_s",
    "tokens_gerados_por_segundo",
    "motivo_encerramento",
    *CAMPOS_HARDWARE,
]


def _ns_para_segundos(valor: int | None) -> float | None:
    if valor is None:
        return None

    return valor / 1_000_000_000


def extrair_metricas(resposta: ChatResponse) -> dict:
    duracao_entrada_s = _ns_para_segundos(
        resposta.prompt_eval_duration
    )
    duracao_geracao_s = _ns_para_segundos(
        resposta.eval_duration
    )

    tokens_gerados = resposta.eval_count
    tokens_por_segundo = None

    if (
        tokens_gerados is not None
        and duracao_geracao_s is not None
        and duracao_geracao_s > 0
    ):
        tokens_por_segundo = tokens_gerados / duracao_geracao_s

    return {
        "tokens_entrada": resposta.prompt_eval_count,
        "tokens_saida": tokens_gerados,
        "duracao_processamento_entrada_s": duracao_entrada_s,
        "duracao_geracao_s": duracao_geracao_s,
        "tokens_gerados_por_segundo": tokens_por_segundo,
        "motivo_encerramento": resposta.done_reason,
    }


def registrar_metricas(
    caminho: Path,
    modelo: str,
    etapa: str,
    status: str,
    duracao_cliente_s: float,
    turno: int | None = None,
    resposta: ChatResponse | None = None,
    metricas_hardware: dict | None = None,
) -> None:
    registro = {
        "sessao": caminho.parent.name,
        "horario": datetime.now().astimezone().isoformat(
            timespec="milliseconds"
        ),
        "modelo": modelo,
        "etapa": etapa,
        "turno": turno,
        "status": status,
        "duracao_cliente_s": duracao_cliente_s,
    }

    if resposta is not None:
        registro.update(extrair_metricas(resposta))
        registro["modelo"] = resposta.model or modelo

    if metricas_hardware is not None:
        registro.update(metricas_hardware)

    for campo, valor in registro.items():
        if isinstance(valor, float):
            if not isfinite(valor):
                raise ValueError(
                    f"Valor numérico inválido em {campo}: {valor}"
                )

            registro[campo] = str(valor).replace(".", ",")

    with open(
        caminho,
        "a",
        encoding="utf-8-sig",
        newline="",
    ) as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=CAMPOS_CSV,
            delimiter=";",
            extrasaction="raise",
        )

        if arquivo.tell() == 0:
            escritor.writeheader()

        escritor.writerow(registro)