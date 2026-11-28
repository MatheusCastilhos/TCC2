# Script responsável pela integração dos componentes da simulação.

from pathlib import Path

from scripts.gerador.gerador import gerar_caso
from scripts.simulador.chat import iniciar_chat
from scripts.feedback.tutor import gerar_feedback
from scripts.feedback.relatorio import gerar_relatorio
from scripts.simulador.historico import criar_historico
from scripts.feedback.avaliacao import carregar_dados_avaliacao
from scripts.simulador.contexto import carregar_prompt, montar_system_prompt


# ============================================================
# CONFIGURAÇÕES
# ============================================================

PASTA_PROJETO = Path(__file__).resolve().parents[1]
PASTA_REGISTROS = PASTA_PROJETO / "registros"

CAMINHO_PROMPT_PACIENTE = (
    PASTA_PROJETO / "prompts" / "persona_paciente.txt"
)

CAMINHO_PROMPT_TUTOR = (
    PASTA_PROJETO / "prompts" / "feedback_tutor.txt"
)

MODELO_PERSONA = "qwen3:4b-instruct-2507-q4_K_M"
MODELO_TUTOR = "medgemma1.5:4b-it-q4_K_M"


# ============================================================
# PREPARAÇÃO DA SESSÃO
# ============================================================

# Gera o paciente e prepara os registros da sessão.
def preparar_sessao() -> dict:

    prontuario = gerar_caso()

    identidade = prontuario["identidade"]

    nome_paciente = (
        f"{identidade['nome']} "
        f"{identidade['sobrenome']}"
    )

    regras_paciente = carregar_prompt(
        CAMINHO_PROMPT_PACIENTE
    )

    system_prompt = montar_system_prompt(
        regras=regras_paciente,
        prontuario=prontuario,
    )

    caminho_historico = criar_historico(
        pasta_registros=PASTA_REGISTROS,
        modelo=MODELO_PERSONA,
        caso=nome_paciente,
        prontuario=prontuario,
    )

    pasta_sessao = caminho_historico.parent

    # Preserva o prompt enviado à persona.
    (pasta_sessao / "prompt_paciente.txt").write_text(
        system_prompt,
        encoding="utf-8",
    )

    return {
        "system_prompt": system_prompt,
        "modelo": MODELO_PERSONA,
        "caminho_historico": caminho_historico,
        "nome_paciente": nome_paciente,
        "idade_paciente": identidade["idade"],
    }


# ============================================================
# GERAÇÃO DO FEEDBACK
# ============================================================

# Gera o feedback educacional e retorna o caminho do PDF.
def gerar_feedback_sessao(pasta_sessao: Path) -> Path | None:

    dados_avaliacao = carregar_dados_avaliacao(
        pasta_sessao
    )

    if dados_avaliacao is None:
        return None

    prompt_tutor = carregar_prompt(
        CAMINHO_PROMPT_TUTOR
    )

    feedback = gerar_feedback(
        modelo=MODELO_TUTOR,
        prompt_tutor=prompt_tutor,
        dados_avaliacao=dados_avaliacao,
        pasta_sessao=pasta_sessao,
    )

    # Preserva o feedback estruturado e validado.
    (pasta_sessao / "feedback.json").write_text(
        feedback.model_dump_json(indent=2),
        encoding="utf-8",
    )

    caminho_relatorio = gerar_relatorio(
        feedback=feedback,
        pasta_sessao=pasta_sessao,
    )

    return caminho_relatorio


# ============================================================
# EXECUÇÃO PELO TERMINAL
# ============================================================

# Executa o fluxo completo utilizando a interface de terminal.
def executar_sessao() -> None:

    dados_sessao = preparar_sessao()

    caminho_historico = dados_sessao[
        "caminho_historico"
    ]

    pasta_sessao = caminho_historico.parent

    # Executa a entrevista pelo terminal.
    iniciar_chat(**dados_sessao)

    print(
        f"Histórico salvo em: {caminho_historico}"
    )

    # Verifica se a sessão permite gerar feedback.
    dados_avaliacao = carregar_dados_avaliacao(
        pasta_sessao
    )

    if dados_avaliacao is None:
        print(
            "Feedback não gerado: a sessão não possui "
            "uma entrevista completa ou uma conclusão diagnóstica."
        )
        return

    print(
        "\nGerando feedback do tutor...",
        flush=True,
    )

    caminho_relatorio = gerar_feedback_sessao(
        pasta_sessao=pasta_sessao,
    )

    print(
        f"Relatório salvo em: {caminho_relatorio}"
    )
