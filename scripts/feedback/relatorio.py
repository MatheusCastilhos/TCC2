# Script para gerar o relatório em PDF com base no feedback do tutor.

from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, PageBreak
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet

from scripts.feedback.tutor import Feedback


# Formata o texto preservando caracteres especiais e quebras de linha.
def _texto(conteudo: str) -> str:
    return escape(conteudo).replace("\n", "<br/>")


# ============================================================
# GERAÇÃO DO RELATÓRIO
# ============================================================

# Gera o relatório em PDF e salva na pasta da sessão.
def gerar_relatorio(feedback: Feedback, pasta_sessao: Path) -> Path:

    caminho_pdf = pasta_sessao / "relatorio.pdf"

    titulo = "Relatório de anamnese simulada"

    estilos = getSampleStyleSheet()

    corpo = ParagraphStyle(
        "Texto do relatório",
        parent=estilos["BodyText"],
        fontSize=11,
        leading=16,
        spaceAfter=6,
    )

    secao = ParagraphStyle(
        "Seção do relatório",
        parent=estilos["Heading2"],
        textColor=colors.HexColor("#244A60"),
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True,
    )

    pergunta = ParagraphStyle(
        "Pergunta reflexiva",
        parent=corpo,
        leftIndent=10,
        spaceBefore=4,
        spaceAfter=10,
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
    # PONTOS FORTES
    # ========================================================

    elementos.append(
        Paragraph("Pontos fortes", secao)
    )

    if not feedback.pontos_fortes:

        elementos.append(
            Paragraph(
                "Nenhum ponto forte registrado "
                "com referência a uma pergunta válida.",
                corpo,
            )
        )

    for ponto in feedback.pontos_fortes:

        elementos.append(
            Paragraph(
                _texto(ponto.observacao),
                corpo,
            )
        )

        elementos.append(
            Paragraph(
                f"<b>Pergunta {ponto.turno_pergunta} "
                f"do entrevistador:</b> "
                + _texto(ponto.evidencia_da_entrevista),
                corpo,
            )
        )

        elementos.append(
            Spacer(1, 3 * mm)
        )


    # ========================================================
    # OPORTUNIDADES DE MELHORIA
    # ========================================================

    elementos.append(
        Paragraph("Oportunidades de melhoria", secao)
    )

    if not feedback.oportunidades_de_melhoria:

        elementos.append(
            Paragraph(
                "Nenhuma oportunidade de melhoria "
                "registrada pelo tutor.",
                corpo,
            )
        )

    for melhoria in feedback.oportunidades_de_melhoria:

        elementos.append(
            Paragraph(
                _texto(melhoria.observacao),
                corpo,
            )
        )

        elementos.append(
            Paragraph(
                "<b>Para refletir:</b> "
                + _texto(melhoria.pergunta_reflexiva),
                pergunta,
            )
        )

        elementos.append(
            Spacer(1, 3 * mm)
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

    for numero, questao in enumerate(
        feedback.reflexao_diagnostica.perguntas_reflexivas,
        start=1,
    ):

        elementos.append(
            Paragraph(
                f"{numero}. {_texto(questao)}",
                pergunta,
            )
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
            + _texto(
                feedback.diagnostico_de_referencia.diagnostico
            )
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

    elementos.append(
        Paragraph(
            _texto(
                feedback.diagnostico_de_referencia.fundamentacao
            ),
            corpo,
        )
    )

    elementos.append(
        Spacer(1, 6 * mm)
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