# Script que gera o relatório em PDF a partir do feedback do tutor.

from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet

from scripts.feedback.tutor import Feedback

# Função auxiliar para formatar o texto preservando quebras de linha e caracteres especiais.
def _texto(conteudo: str) -> str:
    # Preserva as quebras de linha e exibe símbolos como <, > e & literalmente.
    return escape(conteudo).replace("\n", "<br/>")

# Função que gera o relatório em PDF a partir do feedback do tutor.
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
        spaceAfter=6,
        keepWithNext=True,
    )

    elementos = [
        Paragraph(titulo, estilos["Title"]),
        Paragraph(f"Registro da sessão: {_texto(pasta_sessao.name)}", corpo),
        Spacer(1, 4 * mm),
        Paragraph("Pontos fortes", secao),
    ]

    if not feedback.pontos_fortes:
        elementos.append(Paragraph("Nenhum ponto forte registrado pelo tutor.", corpo))

    for ponto in feedback.pontos_fortes:
        elementos.append(Paragraph(_texto(ponto.observacao), corpo))
        elementos.append(Paragraph(
            f"<b>Evidência da entrevista:</b> {_texto(ponto.evidencia_da_entrevista)}",
            corpo,
        ))

    elementos.append(Paragraph("Oportunidades de melhoria", secao))

    if not feedback.oportunidades_de_melhoria:
        elementos.append(Paragraph("Nenhuma melhoria registrada pelo tutor.", corpo))

    for melhoria in feedback.oportunidades_de_melhoria:
        elementos.append(Paragraph(_texto(melhoria.observacao), corpo))
        elementos.append(Paragraph(
            f"<b>Pergunta sugerida:</b> {_texto(melhoria.pergunta_sugerida)}",
            corpo,
        ))

    elementos.append(Paragraph("Avaliação do diagnóstico final", secao))
    elementos.append(Paragraph(_texto(feedback.avaliacao_do_diagnostico), corpo))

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
        caminho_pdf.write_bytes(buffer.getvalue())

    return caminho_pdf