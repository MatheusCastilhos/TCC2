# Script que gera e valida o feedback do tutor a partir dos dados da sessão.

from pathlib import Path
from pydantic import BaseModel, Field

from scripts.inferencia import chamar_modelo
from scripts.feedback.avaliacao import montar_mensagens_tutor
from scripts.simulador.logs import criar_logger, encerrar_logger

# Modelos de dados para o feedback do tutor.
class PontoForte(BaseModel):
    observacao: str
    evidencia_da_entrevista: str

# Modelo para representar uma oportunidade de melhoria.
class OportunidadeDeMelhoria(BaseModel):
    observacao: str
    pergunta_sugerida: str

# Modelo para representar o feedback do tutor.
class Feedback(BaseModel):
    pontos_fortes: list[PontoForte] = Field(max_length=2)
    oportunidades_de_melhoria: list[OportunidadeDeMelhoria] = Field(max_length=2)
    avaliacao_do_diagnostico: str = Field(min_length=1)

# Função que chama o tutor, registra as métricas e devolve a avaliação validada.
def gerar_feedback(modelo: str, prompt_tutor: str, dados_avaliacao: dict, pasta_sessao: Path) -> Feedback:
    
    mensagens = montar_mensagens_tutor(prompt_tutor, dados_avaliacao)
    logger = criar_logger(pasta_sessao / "execucao.log")

    try:
        logger.info("Avaliação do tutor iniciada | modelo=%s", modelo)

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

        feedback = Feedback.model_validate_json(resposta.message.content or "")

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