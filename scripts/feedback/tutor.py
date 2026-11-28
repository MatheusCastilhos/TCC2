# Script responsável pela geração da devolutiva do tutor.

from pathlib import Path
from scripts.inferencia import chamar_modelo
from scripts.simulador.historico import registrar_auditoria
from scripts.simulador.logs import criar_logger, encerrar_logger
from scripts.feedback.avaliacao import montar_contextos_tutor, montar_mensagens_tutor

# ============================================================
# ETAPAS DO TUTOR
# ============================================================

ETAPAS_TUTOR = ("anamnese", "reflexao", "fundamentacao")

# ============================================================
# GERAÇÃO DO FEEDBACK
# ============================================================

def gerar_feedback(modelo: str, prompts_tutor: dict[str, str], dados_avaliacao: dict, pasta_sessao: Path) -> dict[str, str]:

    contextos = montar_contextos_tutor(dados_avaliacao)

    feedback = {}

    logger = criar_logger(pasta_sessao / "execucao.log")

    try:

        logger.info(
            "Avaliação do tutor iniciada | modelo=%s",
            modelo,
        )

        for etapa in ETAPAS_TUTOR:

            logger.info(
                "Etapa do tutor iniciada | etapa=%s",
                etapa,
            )

            mensagens = montar_mensagens_tutor(
                prompt_tutor=prompts_tutor[etapa],
                contexto=contextos[etapa],
            )

            # Registra as mensagens enviadas ao modelo.
            registrar_auditoria(
                pasta_sessao=pasta_sessao,
                evento="prompt_tutor",
                dados={
                    "modelo": modelo,
                    "etapa": etapa,
                    "mensagens": mensagens,
                },
            )

            # Mantém o modelo carregado entre as etapas.
            # Descarrega após a última inferência.
            keep_alive = (
                0 if etapa == ETAPAS_TUTOR[-1] else 300
            )

            resposta = chamar_modelo(
                modelo=modelo,
                mensagens=mensagens,
                caminho_metricas=pasta_sessao / "metricas.csv",
                logger=logger,
                etapa=f"tutor_{etapa}",
                keep_alive=keep_alive,
                num_ctx=8192,
            )

            texto = resposta.message.content or ""

            # Registra a resposta original da etapa.
            registrar_auditoria(
                pasta_sessao=pasta_sessao,
                evento="feedback_bruto",
                dados={
                    "modelo": modelo,
                    "etapa": etapa,
                    "resposta": texto,
                },
            )

            texto = texto.strip()

            # Verifica se o modelo produziu uma resposta.
            if not texto:

                raise ValueError(
                    f"Resposta vazia na etapa: {etapa}"
                )

            # Identifica respostas interrompidas pelo limite
            # de geração.
            if resposta.done_reason == "length":

                raise ValueError(
                    f"Resposta truncada na etapa: {etapa}"
                )

            feedback[etapa] = texto

            logger.info(
                "Etapa do tutor concluída | etapa=%s",
                etapa,
            )

        logger.info(
            "Avaliação do tutor concluída."
        )

        return feedback

    except KeyboardInterrupt:

        logger.info(
            "Avaliação do tutor interrompida."
        )

        raise

    except Exception:

        logger.exception(
            "Falha na avaliação do tutor."
        )

        raise

    finally:

        encerrar_logger(logger)