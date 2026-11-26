# Script para conduzir a anamnese e registrar o histórico da conversa.

from sys import stderr
from pathlib import Path
from time import perf_counter

from scripts.simulador.historico import registrar_mensagem
from scripts.simulador.hardware import identificar_hardware
from scripts.inferencia import INTERVALO_COLETA_S, chamar_modelo
from scripts.simulador.logs import criar_logger, encerrar_logger


# Inicia o chat com o paciente, conduz a entrevista e registra o diagnóstico final.
def iniciar_chat(system_prompt: str, modelo: str, caminho_historico: Path, nome_paciente: str, idade_paciente: int) -> None:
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

    inicio_anamnese = perf_counter()

    try:
        logger.info("Anamnese iniciada | sessão=%s | modelo=%s", caminho_historico.parent.name, modelo)

        try:
            logger.info("Hardware inicial | %s", identificar_hardware())

        except Exception:
            logger.exception("Falha ao identificar informações iniciais do hardware.")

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

        chamar_modelo(
            modelo=modelo,
            mensagens=[],
            caminho_metricas=caminho_metricas,
            logger=logger,
            etapa="carregamento_modelo",
            keep_alive=-1,
        )

        logger.info("Modelo pronto para entrevista.")

        print("\nChat pronto.")
        print("-" * 50)
        print(f"Paciente: {nome_paciente}")
        print(f"Idade: {idade_paciente} anos")
        print("-" * 50)
        print("Digite /sair para finalizar a anamnese.")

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

            registrar_mensagem(caminho=caminho_historico, papel="Usuário", conteudo=pergunta)

            resposta = chamar_modelo(
                modelo=modelo,
                mensagens=mensagens + [mensagem_usuario],
                caminho_metricas=caminho_metricas,
                logger=logger,
                etapa="resposta_modelo",
                keep_alive=-1,
                turno=turno,
            )

            texto_resposta = resposta.message.content or ""

            registrar_mensagem(caminho=caminho_historico, papel="Paciente", conteudo=texto_resposta)

            mensagens.append(mensagem_usuario)
            mensagens.append({
                "role": "assistant",
                "content": texto_resposta,
            })

            turnos_concluidos += 1
            print(f"\nPaciente: {texto_resposta}")


        print("\nAnamnese finalizada.")

        # Impede a avaliação de uma entrevista sem turnos concluídos.
        if turnos_concluidos == 0:
            motivo_encerramento = "sem_entrevista"

            logger.info("Sessão encerrada sem turnos concluídos.")

            print("Nenhuma entrevista foi realizada.")
            return

        while True:
            diagnostico_final = input("\nQual é o seu diagnóstico final?\n").strip()

            if diagnostico_final:
                break

        registrar_mensagem(
            caminho=caminho_historico,
            papel="Diagnóstico final do entrevistador",
            conteudo=diagnostico_final,
        )

        logger.info("Diagnóstico final do entrevistador registrado.")
        print("\nDiagnóstico registrado.")

    except (KeyboardInterrupt, EOFError) as erro:
        status_final = "interrompido"
        motivo_encerramento = type(erro).__name__

        logger.info("Anamnese interrompida | motivo=%s | turno=%s", motivo_encerramento, turno)
        print()

    except Exception as erro:
        status_final = "erro"
        motivo_encerramento = f"{type(erro).__name__}: {erro}"

        logger.exception("Falha na anamnese | turno=%s", turno)
        print(f"\nErro na anamnese: {motivo_encerramento}")

    finally:
        try:
            if carregamento_iniciado:
                print("\nEncerrando o chat...")

                try:
                    chamar_modelo(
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
                        motivo_encerramento = "descarregamento_incompleto"

                    logger.exception("Falha na etapa de descarregamento.")

                    print(
                        "\nFalha na etapa de descarregamento: "
                        f"{type(erro).__name__}: {erro}"
                    )

            duracao_anamnese_s = perf_counter() - inicio_anamnese

            logger.info(
                "Anamnese encerrada | status=%s | motivo=%s | "
                "turnos_recebidos=%s | turnos_concluidos=%s | "
                "duracao_anamnese_s=%.3f",
                status_final,
                motivo_encerramento,
                turno,
                turnos_concluidos,
                duracao_anamnese_s,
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