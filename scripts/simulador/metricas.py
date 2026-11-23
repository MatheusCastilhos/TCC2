# Script que contém funções para extrair métricas de desempenho de respostas de chat e registrar essas métricas em arquivos CSV.

import csv
from pathlib import Path
from math import isfinite
from datetime import datetime

from ollama import ChatResponse
from scripts.simulador.hardware import CAMPOS_HARDWARE

# Definição dos campos que serão registrados no arquivo CSV, incluindo informações sobre a sessão, modelo, etapa, status, duração e métricas de desempenho.
CAMPOS_CSV = [
    "sessao",
    "horario",
    "modelo",
    "etapa",
    "turno",
    "status",
    "duracao_cliente_s",
    "duracao_carregamento_s",
    "tokens_entrada",
    "tokens_saida",
    "duracao_processamento_entrada_s",
    "duracao_geracao_s",
    "tokens_gerados_por_segundo",
    "motivo_encerramento",
    *CAMPOS_HARDWARE,
]

# Função auxiliar para converter valores de nanosegundos para segundos, retornando None se o valor for None.
def _ns_para_segundos(valor: int | None) -> float | None:
    if valor is None:
        return None

    return valor / 1_000_000_000

# Função para extrair métricas de desempenho de uma resposta de chat, incluindo contagem de tokens, duração de processamento e motivo de encerramento.
def extrair_metricas(resposta: ChatResponse) -> dict:
    duracao_entrada_s = _ns_para_segundos(resposta.prompt_eval_duration)
    duracao_geracao_s = _ns_para_segundos(resposta.eval_duration)

    tokens_gerados = resposta.eval_count
    tokens_por_segundo = None

    if (tokens_gerados is not None and duracao_geracao_s is not None and duracao_geracao_s > 0):
        tokens_por_segundo = tokens_gerados / duracao_geracao_s
    
    return {
        "tokens_entrada": resposta.prompt_eval_count,
        "tokens_saida": tokens_gerados,
        "duracao_processamento_entrada_s": duracao_entrada_s,
        "duracao_geracao_s": duracao_geracao_s,
        "tokens_gerados_por_segundo": tokens_por_segundo,
        "motivo_encerramento": resposta.done_reason,
        "duracao_carregamento_s": _ns_para_segundos(resposta.load_duration),
    }

# Função para registrar métricas de desempenho em um arquivo CSV, incluindo informações sobre a sessão, modelo, etapa, status, duração
# e métricas extraídas da resposta de chat e do hardware.
def registrar_metricas(caminho: Path, modelo: str, etapa: str, status: str, duracao_cliente_s: float,
    turno: int | None = None, resposta: ChatResponse | None = None, metricas_hardware: dict | None = None) -> None:
    
    registro = {"sessao": caminho.parent.name, "horario": datetime.now().astimezone().isoformat(timespec="milliseconds"),
        "modelo": modelo, "etapa": etapa, "turno": turno, "status": status, "duracao_cliente_s": duracao_cliente_s,}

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

    with open(caminho, "a", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=CAMPOS_CSV,
            delimiter=";",
            extrasaction="raise",
        )

        if arquivo.tell() == 0:
            escritor.writeheader()

        escritor.writerow(registro)