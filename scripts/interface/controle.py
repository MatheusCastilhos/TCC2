# Script principal para execução da interface do sistema.

import logging
import webbrowser

import gradio as gr

from pathlib import Path
from threading import Event

from scripts.pipeline import preparar_sessao, gerar_feedback_sessao
from scripts.simulador.chat import SessaoAnamnese

# Classe de controle da interface do sistema.
class ControleInterface:

    # FUnção de inicialização da classe, definindo os atributos iniciais da sessão e da interface.
    def __init__(self):

        self.sessao: SessaoAnamnese | None = None
        self.fase = "inicio"
        self.mensagem_final = ""
        self.caminho_relatorio: Path | None = None
        self.evento_encerramento = Event()


    # ========================================================
    # ATUALIZAÇÃO DA INTERFACE
    # ========================================================

    # Função para atualizar a interface com base no estado atual da sessão.
    def atualizar_interface(self, pergunta_pendente: str | None = None):

        historico = []
        identificacao = ""

        if self.sessao is not None:

            identificacao = (
                f"## {self.sessao.nome_paciente}\n"
                f"Idade: {self.sessao.idade_paciente} anos"
            )

            historico = [
                mensagem.copy()
                for mensagem in self.sessao.mensagens
                if mensagem["role"] != "system"
            ]

        # Indicador temporário, exclusivo da interface.
        if pergunta_pendente is not None:

            historico.append({
                "role": "user",
                "content": pergunta_pendente,
            })

            historico.append({
                "role": "assistant",
                "content": (
                    '<span class="digitando-paciente">'
                    '<span>●</span>'
                    '<span>●</span>'
                    '<span>●</span>'
                    '</span>'
                ),
            })

        carregando_paciente = self.fase == "carregando_paciente"
        chat_disponivel = self.fase == "chat"

        return (
            gr.update(visible=self.fase == "inicio"),
            gr.update(
                visible=self.fase in ("carregando_paciente", "chat"),
            ),
            gr.update(visible=self.fase == "diagnostico"),
            gr.update(visible=self.fase == "processamento"),
            gr.update(visible=self.fase == "final"),
            gr.update(
                value=identificacao,
                visible=not carregando_paciente,
            ),
            historico,
            gr.update(
                value="",
                interactive=chat_disponivel and pergunta_pendente is None,
            ),
            "",
            self.mensagem_final,
            gr.update(
                value=str(self.caminho_relatorio)
                if self.caminho_relatorio else None,
                visible=self.caminho_relatorio is not None,
            ),
            gr.update(visible=carregando_paciente),
            gr.update(interactive=chat_disponivel),
            gr.update(interactive=chat_disponivel),
            gr.update(interactive=chat_disponivel),
        )



    # ========================================================
    # INICIALIZAÇÃO
    # ========================================================

    # Função para iniciar a anamnese e preparar a sessão.
    def comecar_anamnese(self):

        if self.fase != "inicio":
            yield self.atualizar_interface()
            return

        # Exibe a interface antes de preparar o paciente.
        self.fase = "carregando_paciente"

        yield self.atualizar_interface()

        try:

            dados = preparar_sessao()

            self.sessao = SessaoAnamnese(**dados)

            self.sessao.iniciar()

            self.fase = "chat"

        except Exception:

            if self.sessao is not None:

                self.sessao.logger.exception(
                    "Falha ao iniciar a interface web."
                )

                self.sessao.encerrar(
                    status="erro",
                    motivo="falha_na_inicializacao",
                )

                self.sessao = None

            self.fase = "final"

            self.mensagem_final = (
                "## Erro na inicialização\n\n"
                "Não foi possível iniciar a anamnese. "
                "Verifique o Ollama e os registros de execução.\n\n"
                "Encerrando o simulador..."
            )

            self.evento_encerramento.set()

        yield self.atualizar_interface()


    # ========================================================
    # INTERAÇÃO COM O PACIENTE
    # ========================================================

    # Função para enviar uma mensagem do usuário para o paciente simulado e obter a resposta.
    def enviar_mensagem(self, pergunta):

        if self.sessao is None or self.fase != "chat":
            yield self.atualizar_interface()
            return

        pergunta = pergunta.strip()

        if not pergunta:
            yield self.atualizar_interface()
            return

        # Exibe a pergunta e o indicador de digitação.
        yield self.atualizar_interface(
            pergunta_pendente=pergunta,
        )

        try:

            self.sessao.responder(pergunta)

        except Exception:

            self.sessao.logger.exception(
                "Falha durante a entrevista pela interface web."
            )

            self.sessao.encerrar(
                status="erro",
                motivo="falha_na_inferencia",
            )

            self.fase = "final"

            self.mensagem_final = (
                "## Erro durante a entrevista\n\n"
                "A sessão foi encerrada e os registros "
                "foram preservados.\n\n"
                "Encerrando o simulador..."
            )

            self.evento_encerramento.set()

        # Substitui o indicador pela resposta definitiva.
        yield self.atualizar_interface()


    # ========================================================
    # CONCLUSÃO DIAGNÓSTICA
    # ========================================================

    # Função para solicitar a conclusão diagnóstica do usuário após a entrevista.
    def solicitar_diagnostico(self):

        if self.sessao is None or self.fase != "chat":
            return self.atualizar_interface()

        if self.sessao.turnos_concluidos == 0:

            raise gr.Error(
                "Realize pelo menos um turno completo "
                "antes de encerrar a anamnese."
            )

        self.fase = "diagnostico"

        return self.atualizar_interface()


    # Função para voltar da fase de conclusão diagnóstica para a fase de entrevista.
    def voltar_entrevista(self):

        if self.fase == "diagnostico":
            self.fase = "chat"

        return self.atualizar_interface()


    # ========================================================
    # GERAÇÃO DO FEEDBACK
    # ========================================================

    # Função para finalizar a anamnese, registrar o diagnóstico e gerar o feedback do tutor.
    def finalizar_anamnese(self, diagnostico=None):

        if self.sessao is None or self.fase != "diagnostico":
            yield self.atualizar_interface()
            return

        if diagnostico is not None and not diagnostico.strip():

            raise gr.Error(
                "Informe uma hipótese diagnóstica "
                "ou selecione a opção Não sei."
            )

        # Exibe a tela de carregamento antes de iniciar o tutor.
        self.fase = "processamento"

        yield self.atualizar_interface()

        try:

            self.sessao.registrar_diagnostico(diagnostico)

            self.sessao.encerrar(
                status="sucesso",
                motivo="anamnese_finalizada",
            )

            self.caminho_relatorio = gerar_feedback_sessao(
                pasta_sessao=self.sessao.pasta_sessao,
                modelo="medgemma1.5:4b-it-q4_K_M",
            )

            if self.caminho_relatorio is None:

                self.mensagem_final = (
                    "## Feedback indisponível\n\n"
                    "Não foi possível gerar o relatório.\n\n"
                    "Encerrando o simulador..."
                )

                self.evento_encerramento.set()

            else:

                if self.abrir_relatorio():

                    self.mensagem_final = (
                        "## Relatório aberto\n"
                        "Encerrando o simulador..."
                    )

                    self.evento_encerramento.set()

                else:

                    self.mensagem_final = (
                        "## Anamnese concluída\n"
                        "Não foi possível abrir automaticamente "
                        "o relatório. Utilize o arquivo abaixo."
                    )

        except Exception:

            if not self.sessao.encerrada:

                self.sessao.logger.exception(
                    "Falha na finalização da entrevista."
                )

                self.sessao.encerrar(
                    status="erro",
                    motivo="falha_na_finalizacao",
                )

            else:

                logging.getLogger(__name__).exception(
                    "Falha na geração do feedback."
                )

            self.mensagem_final = (
                "## Erro na geração do feedback\n\n"
                "Consulte os registros de execução.\n\n"
                "Encerrando o simulador..."
            )

            self.evento_encerramento.set()

        self.fase = "final"

        yield self.atualizar_interface()

    # Função para finalizar a anamnese sem fornecer um diagnóstico, encerrando a sessão e gerando o feedback.
    def finalizar_sem_diagnostico(self):

        yield from self.finalizar_anamnese(None)



    # ========================================================
    # ABERTURA DO RELATÓRIO
    # ========================================================

    # Função para abrir o relatório gerado no navegador padrão do sistema.
    def abrir_relatorio(self) -> bool:

        if self.caminho_relatorio is None:
            return False

        if not self.caminho_relatorio.is_file():
            return False

        try:

            return webbrowser.open(
                self.caminho_relatorio.resolve().as_uri(),
                new=2,
            )

        except Exception:

            logging.getLogger(__name__).exception(
                "Não foi possível abrir o relatório no navegador."
            )

            return False


    # ========================================================
    # QUEBRA DE PERSONAGEM
    # ========================================================

    # Função para registrar uma fuga do personagem durante a entrevista, encerrando a sessão e atualizando a interface.
    def registrar_fuga(self):

        if self.sessao is None or self.fase != "chat":
            return self.atualizar_interface()

        self.sessao.encerrar(
            status="interrompido",
            motivo="fuga_do_personagem",
        )

        self.fase = "final"

        self.mensagem_final = (
            "## Entrevista interrompida\n\n"
            "Foi registrada uma quebra de personagem.\n\n"
            "Nenhum feedback será gerado. Os dados da sessão "
            "foram preservados para análise posterior.\n\n"
            "Encerrando o simulador..."
        )

        self.evento_encerramento.set()

        return self.atualizar_interface()


    # ========================================================
    # ENCERRAMENTO DA APLICAÇÃO
    # ========================================================

    # Função para encerrar a aplicação, encerrando a sessão atual se estiver ativa.
    def encerrar_aplicacao(self):

        if self.sessao is not None and not self.sessao.encerrada:

            self.sessao.encerrar(
                status="interrompido",
                motivo="aplicacao_encerrada",
            )
