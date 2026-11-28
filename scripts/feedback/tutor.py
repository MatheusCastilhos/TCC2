# Script responsável por gerar o feedback do tutor a partir da avaliação do estudante.

from pathlib import Path

from pydantic import BaseModel, Field

from scripts.inferencia import chamar_modelo
from scripts.simulador.historico import registrar_auditoria
from scripts.feedback.avaliacao import montar_mensagens_tutor
from scripts.simulador.logs import criar_logger, encerrar_logger



# ============================================================
# ESTRUTURA DO FEEDBACK
# ============================================================

# Ponto forte produzido pela LLM.
class PontoForteGerado(BaseModel):

    observacao: str = Field(
        description="Conduta positiva do entrevistador."
    )

    turno_pergunta: int = Field(
        ge=1,
        description="Número do TURNO_PERGUNTA correspondente."
    )


# Ponto forte complementado pela aplicação.
class PontoForte(PontoForteGerado):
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


# Estrutura da resposta solicitada à LLM.
class FeedbackGerado(BaseModel):

    pontos_fortes: list[PontoForteGerado] = Field(max_length=2)
    oportunidades_de_melhoria: list[OportunidadeDeMelhoria] = Field(max_length=2)
    reflexao_diagnostica: ReflexaoDiagnostica
    diagnostico_de_referencia: DiagnosticoDeReferencia


# Estrutura final da devolutiva, complementada pela aplicação.
class Feedback(FeedbackGerado):

    pontos_fortes: list[PontoForte] = Field(max_length=2)


# ============================================================
# RECUPERAÇÃO DAS EVIDÊNCIAS
# ============================================================

# Recupera exclusivamente as perguntas originais do entrevistador.
def recuperar_evidencias(pontos_fortes: list[PontoForteGerado],
    transcricao: list[dict], logger) -> list[PontoForte]:

    perguntas_entrevistador = {
        mensagem["turno"]: mensagem["fala"]
        for mensagem in transcricao
        if mensagem["participante"] == "entrevistador"
    }

    pontos_com_evidencia = []

    for ponto in pontos_fortes:

        pergunta_original = perguntas_entrevistador.get(
            ponto.turno_pergunta
        )

        if not pergunta_original:

            logger.warning(
                "Ponto forte rejeitado | turno_pergunta=%s | "
                "motivo=pergunta_inexistente_ou_vazia",
                ponto.turno_pergunta,
            )

            continue

        pontos_com_evidencia.append(
            PontoForte(
                observacao=ponto.observacao,
                turno_pergunta=ponto.turno_pergunta,
                evidencia_da_entrevista=pergunta_original,
            )
        )

    logger.info(
        "Recuperação das evidências | recebidas=%s | "
        "recuperadas=%s | rejeitadas=%s",
        len(pontos_fortes),
        len(pontos_com_evidencia),
        len(pontos_fortes) - len(pontos_com_evidencia),
    )

    return pontos_com_evidencia


# ============================================================
# GERAÇÃO DO FEEDBACK
# ============================================================

# Gera a devolutiva educacional a partir dos dados da avaliação.
def gerar_feedback(modelo: str, prompt_tutor: str, dados_avaliacao: dict, pasta_sessao: Path) -> Feedback:

    mensagens = montar_mensagens_tutor(
        prompt_tutor,
        dados_avaliacao,
    )

    # Registra as mensagens efetivamente enviadas ao tutor.
    registrar_auditoria(
        pasta_sessao=pasta_sessao,
        evento="prompt_tutor",
        dados={
            "modelo": modelo,
            "mensagens": mensagens,
        },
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
            esquema_resposta=FeedbackGerado.model_json_schema(),
            num_ctx=8192,
        )

        # Registra a resposta da LLM antes da validação.
        resposta_bruta = resposta.message.content or ""

        registrar_auditoria(
            pasta_sessao=pasta_sessao,
            evento="feedback_bruto",
            dados={
                "modelo": modelo,
                "resposta": resposta_bruta,
            },
        )

        # Valida a estrutura da resposta produzida pela LLM.
        feedback_gerado = FeedbackGerado.model_validate_json(
            resposta_bruta
        )

        # Recupera as perguntas diretamente da entrevista.
        pontos_fortes = recuperar_evidencias(
            pontos_fortes=feedback_gerado.pontos_fortes,
            transcricao=dados_avaliacao["transcricao"],
            logger=logger,
        )

        # Preserva o diagnóstico de referência original.
        feedback_gerado.diagnostico_de_referencia.diagnostico = (
            dados_avaliacao["prontuario_oculto"]
            ["diagnostico_referencia"]["nome"]
        )

        # Monta a devolutiva final.
        feedback = Feedback(
            pontos_fortes=pontos_fortes,
            oportunidades_de_melhoria=feedback_gerado.oportunidades_de_melhoria,
            reflexao_diagnostica=feedback_gerado.reflexao_diagnostica,
            diagnostico_de_referencia=feedback_gerado.diagnostico_de_referencia,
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