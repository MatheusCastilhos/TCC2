# Script que executa a sessão de simulação, coleta os dados de avaliação e gera o feedback do tutor.

from pathlib import Path

from scripts.feedback.avaliacao import carregar_dados_avaliacao
from scripts.feedback.relatorio import gerar_relatorio
from scripts.feedback.tutor import gerar_feedback
from scripts.simulador.chat import iniciar_chat
from scripts.simulador.contexto import (
    carregar_prompt,
    carregar_prontuario,
    montar_system_prompt,
)
from scripts.simulador.historico import criar_historico


PASTA_PROJETO = Path(__file__).resolve().parents[1]
PASTA_REGISTROS = PASTA_PROJETO / "registros"

MODELO = "qwen3:4b-instruct-2507-q4_K_M"

CAMINHO_PROMPT_PACIENTE = PASTA_PROJETO / "prompts" / "persona_paciente.txt"
CAMINHO_PROMPT_TUTOR = PASTA_PROJETO / "prompts" / "feedback_tutor.txt"
CAMINHO_PRONTUARIO_TESTE = PASTA_PROJETO / "dados_teste" / "daop_001.json"

# Função que executa a sessão de simulação, coleta os dados de avaliação e gera o feedback do tutor.
def executar_sessao() -> None:
    regras = carregar_prompt(CAMINHO_PROMPT_PACIENTE)
    prontuario = carregar_prontuario(CAMINHO_PRONTUARIO_TESTE)

    system_prompt = montar_system_prompt(regras=regras, prontuario=prontuario)

    caminho_historico = criar_historico(pasta_registros=PASTA_REGISTROS, modelo=MODELO, caso=CAMINHO_PRONTUARIO_TESTE.stem, prontuario=prontuario)
    pasta_sessao = caminho_historico.parent

    iniciar_chat(system_prompt=system_prompt, modelo=MODELO, caminho_historico=caminho_historico)

    print(f"Histórico salvo em: {caminho_historico}")

    dados_avaliacao = carregar_dados_avaliacao(pasta_sessao)

    if dados_avaliacao is None:
        print("Feedback pendente: a sessão terminou sem diagnóstico final.")
        return

    prompt_tutor = carregar_prompt(CAMINHO_PROMPT_TUTOR)

    print("\nGerando feedback do tutor...", flush=True)
    feedback = gerar_feedback(modelo=MODELO, prompt_tutor=prompt_tutor, dados_avaliacao=dados_avaliacao, pasta_sessao=pasta_sessao)

    caminho_relatorio = gerar_relatorio(feedback=feedback, pasta_sessao=pasta_sessao)
    
    print(f"Relatório salvo em: {caminho_relatorio}")