# Script responsável pela geração do relatório em PDF.
import mistune
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, PageBreak, ListFlowable, ListItem, HRFlowable


# ============================================================
# FORMATAÇÃO DO TEXTO
# ============================================================

_markdown = mistune.create_markdown(renderer="ast")

# Formatação de textos que não utilizam Markdown.
def _texto(conteudo: str) -> str:
    return escape(conteudo).replace("\n", "<br/>")


# Converte marcações internas em tags aceitas pelo ReportLab.
def _inline_markdown(tokens: list) -> str:

    partes = []

    for token in tokens:

        tipo = token["type"]
        filhos = token.get("children", [])

        texto = (
            _inline_markdown(filhos)
            if filhos
            else escape(token.get("raw", ""))
        )

        if tipo == "strong": texto = f"<b>{texto}</b>"

        elif tipo == "emphasis": texto = f"<i>{texto}</i>"

        elif tipo == "codespan": texto = f'<font name="Courier">{texto}</font>'

        elif tipo == "linebreak": texto = "<br/>"

        elif tipo == "softbreak": texto = " "

        partes.append(texto)

    return "".join(partes)


# Converte blocos Markdown em elementos do ReportLab.
def _blocos_markdown(tokens: list, estilo: ParagraphStyle) -> list:

    elementos = []

    for token in tokens:

        tipo = token["type"]
        filhos = token.get("children", [])

        if tipo == "blank_line":
            continue

        # Parágrafos e títulos.
        if tipo in ("paragraph", "block_text", "heading"):

            texto = _inline_markdown(filhos)

            if tipo == "heading":
                texto = f"<b>{texto}</b>"

            if texto.strip():
                elementos.append(Paragraph(texto, estilo))

        # Listas numeradas e não numeradas.
        elif tipo == "list":

            atributos = token.get("attrs", {})
            ordenada = atributos.get("ordered", False)

            itens = []

            for item in filhos:

                blocos = _blocos_markdown(
                    item.get("children", []),
                    estilo,
                )

                if blocos:
                    itens.append(ListItem(blocos))

            if itens:

                elementos.append(
                    ListFlowable(
                        itens,
                        bulletType="1" if ordenada else "bullet",
                        start=(
                            str(atributos.get("start", 1))
                            if ordenada
                            else None
                        ),
                        bulletFormat="%s." if ordenada else None,
                        leftIndent=18,
                        bulletFontSize=estilo.fontSize,
                        spaceAfter=6,
                    )
                )

        # Separadores horizontais.
        elif tipo == "thematic_break":

            elementos.append(
                HRFlowable(
                    width="100%",
                    thickness=0.5,
                    color=colors.lightgrey,
                    spaceBefore=6,
                    spaceAfter=6,
                )
            )

        # Preservação de conteúdos não tratados explicitamente.
        elif filhos:

            elementos.extend(
                _blocos_markdown(filhos, estilo)
            )

        elif token.get("raw"):

            elementos.append(
                Paragraph(_texto(token["raw"]), estilo)
            )

    return elementos


# Adiciona o conteúdo Markdown ao relatório.
def adicionar_texto(elementos: list, conteudo: str, estilo: ParagraphStyle) -> None:

    tokens = _markdown(conteudo)

    elementos.extend(_blocos_markdown(tokens, estilo))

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
    # AVALIAÇÃO DIAGNÓSTICA E REFLEXÃO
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

    adicionar_texto(
        elementos,
        feedback["reflexao"],
        corpo,
    )

    elementos.append(
        Spacer(1, 6 * mm)
    )

    elementos.append(
        Paragraph(
            "A devolutiva apresentada foi gerada por inteligência "
            "artificial com finalidade educacional e pode conter "
            "imprecisões.",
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