# Script principal para execução da interface do sistema.

import gradio as gr

from pathlib import Path

from scripts.interface.controle import ControleInterface
from scripts.interface.layout import construir_interface


PASTA_ASSETS = Path(__file__).resolve().parent / "assets"

TITULO = "Simulador de Anamnese de Casos Vasculares"

# Função principal para executar a interface do sistema.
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
        )

    finally:

        controle.encerrar_aplicacao()
