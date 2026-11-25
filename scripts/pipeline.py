# Script que executa a sessão de simulação, coleta os dados de avaliação e gera o feedback do tutor.

from pathlib import Path

from scripts.feedback.avaliacao import carregar_dados_avaliacao
from scripts.feedback.relatorio import gerar_relatorio
from scripts.feedback.tutor import gerar_feedback
from scripts.gerador.gerador import gerar_caso
from scripts.simulador.chat import iniciar_chat
from scripts.simulador.contexto import carregar_prompt, montar_system_prompt
from scripts.simulador.historico import criar_historico


PASTA_PROJETO = Path(__file__).resolve().parents[1]
PASTA_REGISTROS = PASTA_PROJETO / "registros"
CAMINHO_PROMPT_PACIENTE = PASTA_PROJETO / "prompts" / "persona_paciente.txt"
CAMINHO_PROMPT_TUTOR = PASTA_PROJETO / "prompts" / "feedback_tutor.txt"

MODELO = "qwen3:4b-instruct-2507-q4_K_M"


def executar_sessao() -> None:
    prontuario = gerar_caso()
    identidade = prontuario["identidade"]
    nome_paciente = f"{identidade['nome']} {identidade['sobrenome']}"

    regras_paciente = carregar_prompt(CAMINHO_PROMPT_PACIENTE)
    system_prompt = montar_system_prompt(
        regras=regras_paciente,
        prontuario=prontuario,
    )

    caminho_historico = criar_historico(
        pasta_registros=PASTA_REGISTROS,
        modelo=MODELO,
        caso=nome_paciente,
        prontuario=prontuario,
    )
    pasta_sessao = caminho_historico.parent

    iniciar_chat(
        system_prompt=system_prompt,
        modelo=MODELO,
        caminho_historico=caminho_historico,
        nome_paciente=nome_paciente,
        idade_paciente = identidade["idade"]
    )

    print(f"Histórico salvo em: {caminho_historico}")

    dados_avaliacao = carregar_dados_avaliacao(pasta_sessao)
    if dados_avaliacao is None:
        print("Feedback pendente: a sessão terminou sem diagnóstico final.")
        return

    prompt_tutor = carregar_prompt(CAMINHO_PROMPT_TUTOR)

    print("\nGerando feedback do tutor...", flush=True)
    feedback = gerar_feedback(
        modelo=MODELO,
        prompt_tutor=prompt_tutor,
        dados_avaliacao=dados_avaliacao,
        pasta_sessao=pasta_sessao,
    )

    caminho_relatorio = gerar_relatorio(
        feedback=feedback,
        pasta_sessao=pasta_sessao,
    )
    print(f"Relatório salvo em: {caminho_relatorio}")