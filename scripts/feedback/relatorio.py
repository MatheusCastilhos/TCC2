# Script responsável pela geração do relatório em PDF.
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, PageBreak

# ============================================================
# FORMATAÇÃO DO TEXTO
# ============================================================

def _texto(conteudo: str) -> str:
    return escape(conteudo).replace("\n", "<br/>")


# Adiciona o texto ao relatório, preservando os parágrafos.
def adicionar_texto(elementos: list, conteudo: str, estilo: ParagraphStyle) -> None:

    for paragrafo in conteudo.split("\n\n"):

        paragrafo = paragrafo.strip()

        if paragrafo:
            elementos.append(Paragraph (_texto(paragrafo), estilo))

# ============================================================
# GERAÇÃO DO RELATÓRIO
# ============================================================

def gerar_relatorio(feedback: dict[str, str], diagnostico_referencia: str, pasta_sessao: Path) -> Path:

    caminho_pdf = pasta_sessao / "relatorio.pdf"

    titulo = "Relatório de anamnese simulada"

    estilos = getSampleStyleSheet()

    corpo = ParagraphStyle(
        "Texto do relatório",
        parent=estilos["BodyText"],
        fontSize=11,
        leading=16,
        spaceAfter=10,
    )

    secao = ParagraphStyle(
        "Seção do relatório",
        parent=estilos["Heading2"],
        textColor=colors.HexColor("#244A60"),
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True,
    )

    diagnostico = ParagraphStyle(
        "Diagnóstico de referência",
        parent=corpo,
        fontSize=13,
        leading=18,
        spaceBefore=6,
        spaceAfter=12,
    )

    elementos = [
        Paragraph(titulo, estilos["Title"]),

        Paragraph(
            f"Registro da sessão: "
            f"{_texto(pasta_sessao.name)}",
            corpo,
        ),

        Paragraph(
            "Devolutiva educacional fundamentada "
            "nos princípios do método socrático.",
            corpo,
        ),

        Spacer(1, 4 * mm),
    ]


    # ========================================================
    # AVALIAÇÃO DA ANAMNESE
    # ========================================================

    elementos.append(
        Paragraph("Avaliação da anamnese", secao)
    )

    adicionar_texto(
        elementos,
        feedback["anamnese"],
        corpo,
    )


    # ========================================================
    # REFLEXÃO DIAGNÓSTICA
    # ========================================================

    elementos.append(
        Paragraph("Reflexão diagnóstica", secao)
    )

    elementos.append(
        Paragraph(
            "Reflita sobre as questões a seguir antes "
            "de consultar o diagnóstico de referência.",
            corpo,
        )
    )

    adicionar_texto(
        elementos,
        feedback["reflexao"],
        corpo,
    )


    # ========================================================
    # DIAGNÓSTICO DE REFERÊNCIA
    # ========================================================

    elementos.append(PageBreak())

    elementos.append(
        Paragraph("Diagnóstico de referência", secao)
    )

    elementos.append(
        Paragraph(
            "<b>"
            + _texto(diagnostico_referencia)
            + "</b>",
            diagnostico,
        )
    )

    elementos.append(
        Paragraph(
            "<b>Fundamentação clínica:</b>",
            corpo,
        )
    )

    adicionar_texto(
        elementos,
        feedback["fundamentacao"],
        corpo,
    )

    elementos.append(
        Spacer(1, 6 * mm)
    )

    elementos.append(
        Paragraph(
            "A fundamentação clínica apresentada é baseada "
            "no prontuário original do caso sintético, "
            "podendo incluir informações que não foram "
            "obtidas durante a entrevista.",
            corpo,
        )
    )

    elementos.append(
        Paragraph(
            "O diagnóstico apresentado corresponde à referência "
            "do caso clínico sintético utilizado nesta simulação. "
            "Não constitui uma confirmação diagnóstica clínica "
            "nem um laudo médico.",
            corpo,
        )
    )


    # ========================================================
    # EXPORTAÇÃO DO PDF
    # ========================================================

    with BytesIO() as buffer:

        documento = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            title=titulo,
            leftMargin=22 * mm,
            rightMargin=22 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
        )

        documento.build(elementos)

        caminho_pdf.write_bytes(
            buffer.getvalue()
        )

    return caminho_pdf