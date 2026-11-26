# Script responsável por gerar o feedback do tutor a partir da avaliação do estudante.

import json

from pathlib import Path

from pydantic import BaseModel, Field

from scripts.inferencia import chamar_modelo
from scripts.feedback.avaliacao import montar_mensagens_tutor
from scripts.simulador.logs import criar_logger, encerrar_logger


# ============================================================
# ESTRUTURA DO FEEDBACK
# ============================================================

# Representa uma conduta pertinente durante a entrevista.
class PontoForte(BaseModel):
    observacao: str
    turno: int = Field(ge=1)
    evidencia_da_entrevista: str = Field(min_length=1)


# Representa uma possibilidade de aprofundamento da investigação.
class OportunidadeDeMelhoria(BaseModel):
    observacao: str
    pergunta_reflexiva: str


# Representa a reflexão sobre o raciocínio diagnóstico.
class ReflexaoDiagnostica(BaseModel):
    perguntas_reflexivas: list[str] = Field(
        min_length=1,
        max_length=3,
    )


# Apresenta o diagnóstico esperado e sua fundamentação.
class DiagnosticoDeReferencia(BaseModel):
    diagnostico: str
    fundamentacao: str


# Estrutura completa da devolutiva educacional.
class Feedback(BaseModel):

    pontos_fortes: list[PontoForte] = Field(max_length=2)
    oportunidades_de_melhoria: list[OportunidadeDeMelhoria] = Field(max_length=2)
    reflexao_diagnostica: ReflexaoDiagnostica
    diagnostico_de_referencia: DiagnosticoDeReferencia


# Valida as evidências dos pontos fortes com base na entrevista.
def validar_evidencias(feedback: Feedback, transcricao: list[dict], logger) -> None:

    falas_entrevistador = {
        mensagem["turno"]: mensagem["fala"]
        for mensagem in transcricao
        if mensagem["participante"] == "entrevistador"
    }

    pontos_validados = []

    for ponto in feedback.pontos_fortes:

        fala_original = falas_entrevistador.get(ponto.turno)

        evidencia = ponto.evidencia_da_entrevista.strip()

        if fala_original is None:
            logger.warning(
                "Evidência rejeitada | turno=%s | "
                "motivo=turno_inexistente | evidencia=%r",
                ponto.turno,
                evidencia,
            )
            continue

        if not evidencia or evidencia not in fala_original:
            logger.warning(
                "Evidência rejeitada | turno=%s | "
                "motivo=trecho_nao_encontrado | evidencia=%r",
                ponto.turno,
                evidencia,
            )
            continue

        pontos_validados.append(ponto)

    logger.info(
        "Validação das evidências | recebidas=%s | "
        "validadas=%s | rejeitadas=%s",
        len(feedback.pontos_fortes),
        len(pontos_validados),
        len(feedback.pontos_fortes) - len(pontos_validados),
    )

    feedback.pontos_fortes = pontos_validados


# ============================================================
# GERAÇÃO DO FEEDBACK
# ============================================================

# Função para gerar o feedback do tutor a partir do modelo de linguagem e dos dados da avaliação.
def gerar_feedback(modelo: str, prompt_tutor: str, dados_avaliacao: dict, pasta_sessao: Path) -> Feedback:

    mensagens = montar_mensagens_tutor(prompt_tutor, dados_avaliacao)

    # Preserva as mensagens efetivamente enviadas ao tutor.
    (pasta_sessao / "prompt_tutor.json").write_text(
        json.dumps(
            mensagens,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    logger = criar_logger(pasta_sessao / "execucao.log")

    try:
        logger.info(
            "Avaliação do tutor iniciada | modelo=%s",
            modelo,
        )

        resposta = chamar_modelo(
            modelo=modelo,
            mensagens=mensagens,
            caminho_metricas=pasta_sessao / "metricas.csv",
            logger=logger,
            etapa="feedback_tutor",
            keep_alive=0,
            esquema_resposta=Feedback.model_json_schema(),
            num_ctx=8192,
        )

        # Preserva a resposta original da LLM para análise experimental.
        resposta_bruta = resposta.message.content or ""

        (pasta_sessao / "feedback_bruto.txt").write_text(
            resposta_bruta,
            encoding="utf-8",
        )

        # Valida a estrutura do feedback.
        feedback = Feedback.model_validate_json(resposta_bruta)

        # Confere as evidências citadas pelo tutor.
        validar_evidencias(
            feedback=feedback,
            transcricao=dados_avaliacao["transcricao"],
            logger=logger,
        )

        # Preserva o diagnóstico de referência original do caso.
        feedback.diagnostico_de_referencia.diagnostico = (
            dados_avaliacao["prontuario_oculto"]
            ["diagnostico_referencia"]["nome"]
        )

        logger.info("Avaliação do tutor validada.")

        return feedback

    except KeyboardInterrupt:
        logger.info("Avaliação do tutor interrompida.")
        raise

    except Exception:
        logger.exception("Falha na avaliação do tutor.")
        raise

    finally:
        encerrar_logger(logger)