# Script para chamar o modelo Ollama e registrar as métricas de cada chamada.
import ollama
from pathlib import Path
from logging import Logger
from time import perf_counter

from scripts.simulador.metricas import registrar_metricas
from scripts.simulador.historico import registrar_auditoria
from scripts.simulador.hardware import ColetorHardware, localizar_servidor_ollama


INTERVALO_COLETA_S = 0.2


# Inicia a coleta de hardware para a etapa atual.
def _iniciar_coleta(logger: Logger, etapa: str, turno: int | None) -> ColetorHardware | None:
    coletor = None

    try:
        servidor = localizar_servidor_ollama()
        coletor = ColetorHardware(servidor=servidor, intervalo_s=INTERVALO_COLETA_S)
        coletor.iniciar()

        return coletor

    except (Exception, KeyboardInterrupt) as erro:
        logger.exception("Falha ao iniciar coleta de hardware | etapa=%s | turno=%s", etapa, turno)

        _, interrupcao = _encerrar_coleta(coletor, logger, etapa, turno)

        if isinstance(erro, KeyboardInterrupt):
            raise

        if interrupcao is not None:
            raise interrupcao

        return None


# Encerra a coleta e recupera as métricas, inclusive em caso de interrupção.
def _encerrar_coleta(coletor: ColetorHardware | None, logger: Logger, etapa: str, turno: int | None) -> tuple[dict | None, KeyboardInterrupt | None]:
    if coletor is None:
        return None, None

    metricas = None
    interrupcao = None

    try:
        try:
            metricas = coletor.encerrar()

        except KeyboardInterrupt as erro:
            interrupcao = erro

            # O coletor armazena o resultado antes de propagar Ctrl+C.
            metricas = coletor.encerrar()

    except (Exception, KeyboardInterrupt) as erro:
        if isinstance(erro, KeyboardInterrupt) and interrupcao is None:
            interrupcao = erro

        logger.exception("Falha ao encerrar coleta de hardware | etapa=%s | turno=%s", etapa, turno)

    for falha in coletor.erros:
        logger.warning("Hardware | etapa=%s | turno=%s | %s", etapa, turno, falha)

    logger.info("Coleta hardware | etapa=%s | turno=%s | duracao_coleta_s=%s", etapa, turno, coletor.duracao_s)

    return metricas, interrupcao


# Executa uma chamada ao modelo e registra o resultado no CSV da sessão.
def chamar_modelo(modelo: str, mensagens: list[dict], caminho_metricas: Path, logger: Logger, etapa: str,
    keep_alive: int, turno: int | None = None, esquema_resposta: dict | None = None, num_ctx: int = 8192) -> ollama.ChatResponse:
    coletor = _iniciar_coleta(logger, etapa, turno)

    resposta = None
    erro_chamada = None
    inicio = perf_counter()

    try:
        resposta = ollama.chat(
            model=modelo,
            messages=mensagens,
            stream=False,
            keep_alive=keep_alive,
            format=esquema_resposta,
            think=False,
            options={"num_ctx": num_ctx},
        )

    except (Exception, KeyboardInterrupt) as erro:
        erro_chamada = erro

    finally:
        # O cronômetro da chamada termina antes do encerramento da coleta.
        duracao_cliente_s = perf_counter() - inicio
        metricas_hardware, interrupcao_coleta = _encerrar_coleta(coletor, logger, etapa, turno)

    status = "sucesso"

    if erro_chamada is not None:
        status = (
            "interrompido"
            if isinstance(erro_chamada, KeyboardInterrupt)
            else "erro"
        )

    try:
        registrar_metricas(
            caminho=caminho_metricas,
            modelo=modelo,
            etapa=etapa,
            status=status,
            duracao_cliente_s=duracao_cliente_s,
            turno=turno,
            resposta=resposta,
            metricas_hardware=metricas_hardware,
        )

    except (Exception, KeyboardInterrupt):
        if erro_chamada is None and interrupcao_coleta is None:
            raise

        logger.exception("Falha ao registrar métricas | etapa=%s | turno=%s", etapa, turno)

    # Preserva a falha original da chamada, quando houver.
    if erro_chamada is not None:
        raise erro_chamada

    if interrupcao_coleta is not None:
        raise interrupcao_coleta

    assert resposta is not None

    # Tratamento específico do thinking do MedGemma 1.5 4B.
    if (
        modelo == "medgemma1.5:4b-it-q4_K_M"
        and etapa in ("resposta_modelo", "feedback_tutor")
    ):

        texto_bruto = resposta.message.content or ""

        thinking = None
        texto_final = texto_bruto.strip()

        if "<unused95>" in texto_bruto:

            thinking, texto_final = texto_bruto.split(
                "<unused95>", 1
            )

            thinking = (
                thinking.strip()
                .removeprefix("<unused94>")
                .lstrip()
                .removeprefix("thought")
                .strip()
            )

            texto_final = texto_final.strip()

        elif "<unused94>" in texto_bruto:

            thinking = texto_bruto
            texto_final = ""

        # Registra a saída original para análise experimental.
        registrar_auditoria(
            pasta_sessao=caminho_metricas.parent,
            evento="resposta_medgemma",
            dados={
                "modelo": modelo,
                "etapa": etapa,
                "turno": turno,
                "resposta_bruta": texto_bruto,
                "thinking": thinking,
                "resposta_final": texto_final,
            },
        )

        if (
            not texto_final
            or "<unused94>" in texto_final
            or "<unused95>" in texto_final
        ):
            raise ValueError(
                "MedGemma não produziu uma resposta final válida."
            )

        resposta.message.content = texto_final

    # Tratamento específico do thinking do LFM2.5 8B-A1B.
    if (
        modelo == "lfm2.5:8b-a1b-q4_K_M"
        and etapa in ("resposta_modelo", "feedback_tutor")
    ):

        texto_bruto = resposta.message.content or ""

        thinking = getattr(resposta.message, "thinking", None)
        texto_final = texto_bruto.strip()

        if texto_final.startswith("<think>"):

            if "</think>" in texto_final:

                thinking, texto_final = texto_final.split(
                    "</think>", 1
                )

                thinking = (
                    thinking.removeprefix("<think>").strip()
                )

                texto_final = texto_final.strip()

            else:

                thinking = texto_final
                texto_final = ""

        # Registra a saída original para análise experimental.
        registrar_auditoria(
            pasta_sessao=caminho_metricas.parent,
            evento="resposta_lfm",
            dados={
                "modelo": modelo,
                "etapa": etapa,
                "turno": turno,
                "resposta_bruta": texto_bruto,
                "thinking": thinking,
                "resposta_final": texto_final,
            },
        )

        if (
            not texto_final
            or "<think>" in texto_final
            or "</think>" in texto_final
        ):
            raise ValueError(
                "LFM2.5 não produziu uma resposta final válida."
            )

        resposta.message.content = texto_final
    
    return resposta