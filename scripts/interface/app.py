# Script principal para execução da interface do sistema.

import time

import gradio as gr

from pathlib import Path

from scripts.interface.controle import ControleInterface
from scripts.interface.layout import construir_interface


PASTA_ASSETS = Path(__file__).resolve().parent / "assets"

TITULO = "Simulador de Anamnese de Casos Vasculares"


def executar_interface() -> None:

    controle = ControleInterface()

    aplicativo = construir_interface(controle=controle, titulo=TITULO)

    tema = gr.themes.Soft(
        primary_hue="teal",
        secondary_hue="blue",
        neutral_hue="slate",
        font=["Arial", "Helvetica", "sans-serif"],
    )

    css = (PASTA_ASSETS / "estilos.css").read_text(encoding="utf-8")

    javascript = (PASTA_ASSETS / "tema.js").read_text(encoding="utf-8")

    try:

        aplicativo.queue().launch(
            server_name="127.0.0.1",
            inbrowser=True,
            share=False,
            theme=tema,
            css=css,
            js=javascript,
            prevent_thread_lock=True,
        )

        # Aguarda a solicitação de encerramento.
        while not controle.evento_encerramento.wait(timeout=0.25):
            pass

        # Permite que o navegador receba a última atualização.
        time.sleep(3)

    except KeyboardInterrupt:

        pass

    finally:

        try:
            controle.encerrar_aplicacao()
        finally:
            aplicativo.close()
