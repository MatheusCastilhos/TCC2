from logging import Logger
from pathlib import Path
from sys import stderr
from time import perf_counter

import ollama

from simulador.hardware import (
    ColetorHardware,
    identificar_hardware,
    localizar_servidor_ollama,
)
from simulador.historico import registrar_mensagem
from simulador.logs import criar_logger, encerrar_logger
from simulador.metricas import registrar_metricas


INTERVALO_COLETA_S = 0.2


def _iniciar_coleta(
    logger: Logger,
    etapa: str,
    turno: int | None,
) -> ColetorHardware | None:
    coletor = None

    try:
        servidor = localizar_servidor_ollama()

        coletor = ColetorHardware(
            servidor=servidor,
            intervalo_s=INTERVALO_COLETA_S,
        )
        coletor.iniciar()

        return coletor

    except (Exception, KeyboardInterrupt) as erro:
        logger.exception(
            "Falha ao iniciar coleta de hardware | etapa=%s | turno=%s",
            etapa,
            turno,
        )

        _, interrupcao = _encerrar_coleta(
            coletor,
            logger,
            etapa,
            turno,
        )

        if isinstance(erro, KeyboardInterrupt):
            raise

        if interrupcao is not None:
            raise interrupcao

        return None


def _encerrar_coleta(
    coletor: ColetorHardware | None,
    logger: Logger,
    etapa: str,
    turno: int | None,
) -> tuple[dict | None, KeyboardInterrupt | None]:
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
        if isinstance(erro, KeyboardInterrupt):
            if interrupcao is None:
                interrupcao = erro

        logger.exception(
            "Falha ao encerrar coleta de hardware | etapa=%s | turno=%s",
            etapa,
            turno,
        )

    for falha in coletor.erros:
        logger.warning(
            "Hardware | etapa=%s | turno=%s | %s",
            etapa,
            turno,
            falha,
        )

    logger.info(
        "Coleta hardware | etapa=%s | turno=%s | duracao_coleta_s=%s",
        etapa,
        turno,
        coletor.duracao_s,
    )

    return metricas, interrupcao


def _chamar_modelo(
    modelo: str,
    mensagens: list[dict],
    caminho_metricas: Path,
    logger: Logger,
    etapa: str,
    keep_alive: int,
    turno: int | None = None,
) -> ollama.ChatResponse:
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
        )

    except (Exception, KeyboardInterrupt) as erro:
        erro_chamada = erro

    finally:
        # O cronômetro da chamada termina antes do cleanup da coleta.
        duracao_cliente_s = perf_counter() - inicio

        metricas_hardware, interrupcao_coleta = _encerrar_coleta(
            coletor,
            logger,
            etapa,
            turno,
        )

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

        logger.exception(
            "Falha ao registrar métricas | etapa=%s | turno=%s",
            etapa,
            turno,
        )

    # Preserva a falha original da chamada, quando houver.
    if erro_chamada is not None:
        raise erro_chamada

    if interrupcao_coleta is not None:
        raise interrupcao_coleta

    assert resposta is not None
    return resposta


def iniciar_chat(
    system_prompt: str,
    modelo: str,
    caminho_historico: Path,
) -> None:
    caminho_metricas = caminho_historico.with_name("metricas.csv")
    caminho_log = caminho_historico.with_name("execucao.log")

    logger = criar_logger(caminho_log)

    mensagens = [
        {
            "role": "system",
            "content": system_prompt,
        }
    ]

    carregamento_iniciado = False
    turno = 0
    turnos_concluidos = 0

    status_final = "sucesso"
    motivo_encerramento = "/sair"

    inicio_sessao = perf_counter()

    try:
        logger.info(
            "Sessão iniciada | sessão=%s | modelo=%s",
            caminho_historico.parent.name,
            modelo,
        )

        try:
            logger.info(
                "Hardware inicial | %s",
                identificar_hardware(),
            )

        except Exception:
            logger.exception(
                "Falha ao identificar informações iniciais do hardware."
            )

        logger.info(
            "Configuração da coleta | intervalo_s=%s | "
            "cpu=percentual_da_capacidade_total_logica | "
            "ram=soma_RSS_servidor_e_descendentes | "
            "gpu_e_vram=placa_inteira | "
            "gpu_min_duracao_s=1.0 | gpu_min_amostras=2",
            INTERVALO_COLETA_S,
        )

        print("Carregando o modelo...")
        carregamento_iniciado = True

        _chamar_modelo(
            modelo=modelo,
            mensagens=[],
            caminho_metricas=caminho_metricas,
            logger=logger,
            etapa="carregamento_modelo",
            keep_alive=-1,
        )

        logger.info("Modelo pronto para entrevista.")
        print("\nChat pronto. Digite /sair para encerrar.")

        while True:
            pergunta = input("\n>>> ").strip()

            if pergunta.lower() == "/sair":
                break

            if not pergunta:
                continue

            turno += 1

            mensagem_usuario = {
                "role": "user",
                "content": pergunta,
            }

            registrar_mensagem(
                caminho=caminho_historico,
                papel="Usuário",
                conteudo=pergunta,
            )

            resposta = _chamar_modelo(
                modelo=modelo,
                mensagens=mensagens + [mensagem_usuario],
                caminho_metricas=caminho_metricas,
                logger=logger,
                etapa="resposta_modelo",
                keep_alive=-1,
                turno=turno,
            )

            texto_resposta = resposta.message.content or ""

            registrar_mensagem(
                caminho=caminho_historico,
                papel="Paciente",
                conteudo=texto_resposta,
            )

            mensagens.append(mensagem_usuario)
            mensagens.append({
                "role": "assistant",
                "content": texto_resposta,
            })

            turnos_concluidos += 1

            print(f"\nPaciente: {texto_resposta}")

    except (KeyboardInterrupt, EOFError) as erro:
        status_final = "interrompido"
        motivo_encerramento = type(erro).__name__

        logger.info(
            "Sessão interrompida | motivo=%s | turno=%s",
            motivo_encerramento,
            turno,
        )

        print()

    except Exception as erro:
        status_final = "erro"
        motivo_encerramento = f"{type(erro).__name__}: {erro}"

        logger.exception(
            "Falha na sessão | turno=%s",
            turno,
        )

        print(f"\nErro na sessão: {motivo_encerramento}")

    finally:
        try:
            if carregamento_iniciado:
                print("\nEncerrando o chat...")

                try:
                    _chamar_modelo(
                        modelo=modelo,
                        mensagens=[],
                        caminho_metricas=caminho_metricas,
                        logger=logger,
                        etapa="descarregamento_modelo",
                        keep_alive=0,
                    )

                    logger.info("Descarregamento concluído.")

                except (Exception, KeyboardInterrupt) as erro:
                    if status_final == "sucesso":
                        status_final = (
                            "interrompido"
                            if isinstance(erro, KeyboardInterrupt)
                            else "erro"
                        )
                        motivo_encerramento = (
                            "descarregamento_incompleto"
                        )

                    logger.exception(
                        "Falha na etapa de descarregamento."
                    )

                    print(
                        "\nFalha na etapa de descarregamento: "
                        f"{type(erro).__name__}: {erro}"
                    )

            duracao_sessao_s = perf_counter() - inicio_sessao

            logger.info(
                "Sessão encerrada | status=%s | motivo=%s | "
                "turnos_recebidos=%s | turnos_concluidos=%s | "
                "duracao_sessao_s=%.3f",
                status_final,
                motivo_encerramento,
                turno,
                turnos_concluidos,
                duracao_sessao_s,
            )

        finally:
            try:
                encerrar_logger(logger)

            except (Exception, KeyboardInterrupt) as erro:
                print(
                    "\nFalha ao fechar o log: "
                    f"{type(erro).__name__}: {erro}",
                    file=stderr,
                )

        print("\nConversa encerrada.")