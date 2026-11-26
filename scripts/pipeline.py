# Script responsável pela execução completa da simulação.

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

CAMINHO_PROMPT_PACIENTE = (PASTA_PROJETO / "prompts" / "persona_paciente.txt")

CAMINHO_PROMPT_TUTOR = (PASTA_PROJETO / "prompts" / "feedback_tutor.txt")

MODELO = "qwen3:4b-instruct-2507-q8_0"


# ============================================================
# EXECUÇÃO DA SESSÃO
# ============================================================

# Função principal que conduz a simulação completa, desde a geração do paciente sintético até a produção do relatório final.
def executar_sessao() -> None:

    # Geração do paciente sintético.
    prontuario = gerar_caso()

    identidade = prontuario["identidade"]

    nome_paciente = (
        f"{identidade['nome']} "
        f"{identidade['sobrenome']}"
    )

    # Construção do prompt personalizado do paciente.
    regras_paciente = carregar_prompt(CAMINHO_PROMPT_PACIENTE)

    system_prompt = montar_system_prompt(
        regras=regras_paciente,
        prontuario=prontuario,
    )

    # Criação dos registros da sessão.
    caminho_historico = criar_historico(
        pasta_registros=PASTA_REGISTROS,
        modelo=MODELO,
        caso=nome_paciente,
        prontuario=prontuario,
    )

    pasta_sessao = caminho_historico.parent

    # Preserva o prompt efetivamente enviado à persona.
    (pasta_sessao / "prompt_paciente.txt").write_text(system_prompt, encoding="utf-8")

    # Execução da entrevista simulada.
    iniciar_chat(
        system_prompt=system_prompt,
        modelo=MODELO,
        caminho_historico=caminho_historico,
        nome_paciente=nome_paciente,
        idade_paciente=identidade["idade"],
    )

    print(f"Histórico salvo em: {caminho_historico}")

    # Carregamento dos dados necessários à avaliação.
    dados_avaliacao = carregar_dados_avaliacao(pasta_sessao)

    if dados_avaliacao is None:
        print(
            "Feedback não gerado: a sessão não possui "
            "uma entrevista completa ou um diagnóstico final."
        )
        return

    # Carregamento das instruções do tutor socrático.
    prompt_tutor = carregar_prompt(CAMINHO_PROMPT_TUTOR)

    print(
        "\nGerando feedback do tutor...",
        flush=True,
    )

    # Geração da devolutiva educacional.
    feedback = gerar_feedback(
        modelo=MODELO,
        prompt_tutor=prompt_tutor,
        dados_avaliacao=dados_avaliacao,
        pasta_sessao=pasta_sessao,
    )

    # Preserva o feedback estruturado antes da geração do PDF.
    (pasta_sessao / "feedback.json").write_text(feedback.model_dump_json(indent=2), encoding="utf-8")

    # Geração do relatório final.
    caminho_relatorio = gerar_relatorio(feedback=feedback, pasta_sessao=pasta_sessao)

    print(f"Relatório salvo em: {caminho_relatorio}")
