# Script responsável por construir a interface do simulador de entrevista clínica.

import gradio as gr

from scripts.interface.controle import ControleInterface


# Função principal para construir a interface do simulador.
def construir_interface(controle: ControleInterface, titulo: str) -> gr.Blocks:

    with gr.Blocks(title=titulo) as aplicativo:

        with gr.Column(elem_id="pagina"):

            with gr.Column(elem_id="conteudo"):

                gr.Markdown(
                    f"# {titulo}",
                    elem_id="titulo",
                    elem_classes=["texto-centralizado"],
                )


                # ============================================
                # TELA INICIAL
                # ============================================

                with gr.Column(
                    visible=True,
                    elem_classes=["tela"],
                ) as tela_inicio:

                    gr.Markdown(
                        """
                        Realize uma entrevista clínica com um
                        paciente simulado.

                        Ao finalizar a anamnese, você receberá
                        uma devolutiva educacional sobre sua
                        condução da entrevista e seu raciocínio
                        diagnóstico.
                        """,
                        elem_id="apresentacao",
                        elem_classes=["texto-centralizado"],
                    )

                    with gr.Row(
                        elem_classes=["linha-botoes"],
                    ):

                        botao_comecar = gr.Button(
                            "Começar anamnese",
                            variant="primary",
                            scale=0,
                            min_width=0,
                            elem_classes=[
                                "botao-compacto",
                                "botao-verde",
                            ],
                        )


                # ============================================
                # TELA DA ENTREVISTA
                # ============================================

                with gr.Column(
                    visible=False,
                    elem_classes=["tela"],
                ) as tela_chat:

                    carregamento_paciente = gr.HTML(
                        """
                        <div class="carregamento-paciente" role="status">
                            <div class="carregamento-animacao"
                                aria-hidden="true"></div>
                            <h2>Gerando paciente...</h2>
                            <p>Preparando o caso clínico e carregando o modelo.</p>
                        </div>
                        """,
                        visible=False,
                    )
                    
                    identificacao_paciente = gr.Markdown(
                        elem_id="identificacao",
                        elem_classes=["texto-centralizado"],
                    )

                    chat = gr.Chatbot(
                        label="Entrevista clínica",
                        show_label=False,
                        height=420,
                        layout="bubble",
                        buttons=[],
                        group_consecutive_messages=False,
                        elem_id="chat",
                    )

                    with gr.Row(
                        elem_id="linha-mensagem",
                    ):

                        campo_mensagem = gr.Textbox(
                            placeholder="Digite sua pergunta...",
                            show_label=False,
                            scale=1,
                            lines=1,
                            elem_id="campo-mensagem",
                        )

                        botao_enviar = gr.Button(
                            "Enviar",
                            variant="primary",
                            scale=0,
                            min_width=0,
                            elem_classes=[
                                "botao-compacto",
                                "botao-verde",
                            ],
                        )

                    with gr.Row(
                        elem_classes=["linha-botoes"],
                    ):

                        botao_fuga = gr.Button(
                            "Fugiu do personagem",
                            scale=0,
                            min_width=0,
                            elem_classes=[
                                "botao-compacto",
                                "botao-vermelho",
                            ],
                        )

                        botao_encerrar = gr.Button(
                            "Encerrar anamnese",
                            variant="primary",
                            scale=0,
                            min_width=0,
                            elem_classes=[
                                "botao-compacto",
                                "botao-azul",
                            ],
                        )


                # ============================================
                # TELA DA CONCLUSÃO DIAGNÓSTICA
                # ============================================

                with gr.Column(
                    visible=False,
                    elem_classes=["tela"],
                ) as tela_diagnostico:

                    gr.Markdown(
                        """
                        ## Conclusão diagnóstica

                        Com base nas informações obtidas durante
                        a entrevista, qual é sua hipótese
                        diagnóstica?
                        """,
                        elem_classes=["texto-centralizado"],
                    )

                    campo_diagnostico = gr.Textbox(
                        label="Hipótese diagnóstica",
                        show_label=False,
                        placeholder="Informe sua hipótese...",
                        lines=5,
                        elem_id="campo-diagnostico",
                    )

                    with gr.Row(
                        elem_classes=["linha-botoes"],
                    ):

                        botao_nao_sei = gr.Button(
                            "Não sei",
                            scale=0,
                            min_width=0,
                            elem_classes=[
                                "botao-compacto",
                                "botao-amarelo",
                            ],
                        )

                        botao_confirmar = gr.Button(
                            "Enviar diagnóstico",
                            variant="primary",
                            scale=0,
                            min_width=0,
                            elem_classes=[
                                "botao-compacto",
                                "botao-verde",
                            ],
                        )

                    with gr.Row(
                        elem_classes=["linha-botoes"],
                    ):

                        botao_voltar = gr.Button(
                            "Voltar à entrevista",
                            scale=0,
                            min_width=0,
                            elem_classes=[
                                "botao-compacto",
                                "botao-secundario",
                            ],
                        )


                # ============================================
                # TELA DE PROCESSAMENTO
                # ============================================

                with gr.Column(
                    visible=False,
                    elem_classes=["tela"],
                ) as tela_processamento:

                    gr.HTML(
                        """
                        <div class="carregamento-container">
                            <div class="carregamento-animacao"
                                 aria-hidden="true"></div>
                        </div>
                        """
                    )

                    gr.Markdown(
                        """
                        ## Gerando sua devolutiva...

                        O tutor está analisando sua entrevista
                        e preparando o relatório.

                        Esse processo pode levar alguns minutos.
                        """,
                        elem_classes=["texto-centralizado"],
                    )


                # ============================================
                # TELA FINAL
                # ============================================

                with gr.Column(
                    visible=False,
                    elem_classes=["tela"],
                ) as tela_final:

                    texto_final = gr.Markdown(
                        elem_classes=["texto-centralizado"],
                    )

                    arquivo_pdf = gr.File(
                        label="Relatório da anamnese",
                        interactive=False,
                        visible=False,
                    )


        # ====================================================
        # EVENTOS DA INTERFACE
        # ====================================================

        saidas = [
            tela_inicio,
            tela_chat,
            tela_diagnostico,
            tela_processamento,
            tela_final,
            identificacao_paciente,
            chat,
            campo_mensagem,
            campo_diagnostico,
            texto_final,
            arquivo_pdf,
            carregamento_paciente,
            botao_enviar,
            botao_fuga,
            botao_encerrar,
        ]

        opcoes_evento = {
            "outputs": saidas,
            "concurrency_id": "simulador",
            "concurrency_limit": 1,
        }

        # Fecha a aba quando o simulador solicita encerramento.
        fechar_aba = """
        (mensagem) => {
            if (
                mensagem &&
                mensagem.includes("Encerrando o simulador...")
            ) {
                setTimeout(() => {
                    window.close();
                }, 2000);
            }
        }
        """

        # Iniciar anamnese.
        botao_comecar.click(
            fn=controle.comecar_anamnese,
            show_progress="hidden",
            trigger_mode="once",
            **opcoes_evento,
        ).then(
            fn=None,
            inputs=texto_final,
            outputs=None,
            js=fechar_aba,
            queue=False,
        )


        # Enviar mensagem pelo botão ou pela tecla Enter.
        gr.on(
            triggers=[
                botao_enviar.click,
                campo_mensagem.submit,
            ],
            fn=controle.enviar_mensagem,
            inputs=campo_mensagem,
            show_progress="hidden",
            trigger_mode="once",
            **opcoes_evento,
        ).then(
            fn=None,
            inputs=texto_final,
            outputs=None,
            js=fechar_aba,
            queue=False,
        )


        # Encerrar a entrevista.
        botao_encerrar.click(
            fn=controle.solicitar_diagnostico,
            show_progress="hidden",
            **opcoes_evento,
        )


        # Retornar à entrevista.
        botao_voltar.click(
            fn=controle.voltar_entrevista,
            show_progress="hidden",
            **opcoes_evento,
        )



        # Finalizar com hipótese diagnóstica.
        botao_confirmar.click(
            fn=controle.finalizar_anamnese,
            inputs=campo_diagnostico,
            show_progress="hidden",
            **opcoes_evento,
        ).then(
            fn=None,
            inputs=texto_final,
            outputs=None,
            js=fechar_aba,
            queue=False,
        )

        # Finalizar sem hipótese diagnóstica.
        botao_nao_sei.click(
            fn=controle.finalizar_sem_diagnostico,
            show_progress="hidden",
            **opcoes_evento,
        ).then(
            fn=None,
            inputs=texto_final,
            outputs=None,
            js=fechar_aba,
            queue=False,
        )

        # Registrar quebra de personagem.
        botao_fuga.click(
            fn=controle.registrar_fuga,
            show_progress="hidden",
            **opcoes_evento,
        ).then(
            fn=None,
            inputs=texto_final,
            outputs=None,
            js=fechar_aba,
            queue=False,
        )

    return aplicativo
