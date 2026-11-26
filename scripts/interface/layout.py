# Script responsável por construir a interface do simulador de entrevista clínica.

import gradio as gr

from scripts.interface.controle import ControleInterface

# Função principal para construir a interface do simulador de entrevista clínica.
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
                                "botao-secundario",
                            ],
                        )

                        botao_encerrar = gr.Button(
                            "Encerrar anamnese",
                            variant="primary",
                            scale=0,
                            min_width=0,
                            elem_classes=[
                                "botao-compacto",
                                "botao-verde",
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
                                "botao-azul",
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
            tela_final,
            identificacao_paciente,
            chat,
            campo_mensagem,
            campo_diagnostico,
            texto_final,
            arquivo_pdf,
        ]

        opcoes_evento = {
            "outputs": saidas,
            "concurrency_id": "simulador",
            "concurrency_limit": 1,
        }

        botao_comecar.click(
            fn=controle.comecar_anamnese,
            **opcoes_evento,
        )

        botao_enviar.click(
            fn=controle.enviar_mensagem,
            inputs=campo_mensagem,
            **opcoes_evento,
        )

        campo_mensagem.submit(
            fn=controle.enviar_mensagem,
            inputs=campo_mensagem,
            **opcoes_evento,
        )

        botao_encerrar.click(
            fn=controle.solicitar_diagnostico,
            **opcoes_evento,
        )

        botao_voltar.click(
            fn=controle.voltar_entrevista,
            **opcoes_evento,
        )

        botao_confirmar.click(
            fn=controle.finalizar_anamnese,
            inputs=campo_diagnostico,
            **opcoes_evento,
        )

        botao_nao_sei.click(
            fn=controle.finalizar_sem_diagnostico,
            **opcoes_evento,
        )

        botao_fuga.click(
            fn=controle.registrar_fuga,
            **opcoes_evento,
        )

    return aplicativo
