from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from pathlib import Path

def _header_footer(c: canvas.Canvas, doc, query_text: str | None = None):
    width, height = A4
    c.saveState()
    c.setFont("Helvetica-Bold", 10)
    c.drawString(40, height - 40, "Juris-Assistant – Resultados de búsqueda")
    if query_text:
        c.setFont("Helvetica", 9)
        q = query_text.strip()
        if len(q) > 120:
            q = q[:117] + "…"
        c.drawString(40, height - 55, f"Consulta: \u201C{q}\u201D")
    page_number = c.getPageNumber()
    text = f"Página {page_number}"
    c.setFont("Helvetica", 9)
    c.drawRightString(width - 40, 25, text)
    c.restoreState()

class HeaderFooterTemplate(SimpleDocTemplate):
    def __init__(self, *args, query_text: str | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.query_text = query_text
    def onFirstPage(self, canvas, doc):
        _header_footer(canvas, doc, self.query_text)
    def onLaterPages(self, canvas, doc):
        _header_footer(canvas, doc, self.query_text)

# Generates a PDF report with metadata and summary.
def write_pdf(rows, output_path: Path, query: str | None = None):
    doc = HeaderFooterTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=70,
        bottomMargin=50,
        query_text=query,
    )
    styles = getSampleStyleSheet()
    normal = styles["Normal"]
    bold = ParagraphStyle("bold", parent=normal, fontName="Helvetica-Bold", spaceAfter=4)
    story = []
    story.append(Paragraph("<b>Informe de Sentencias Extraídas del CENDOJ</b>", styles["Title"]))
    story.append(Spacer(1, 10))
    if query:
        safe_q = query.replace("<", "&lt;").replace(">", "&gt;")
        story.append(Paragraph(f"<b>Resultados de búsqueda:</b> “{safe_q}”", normal))
        story.append(Spacer(1, 8))
    for i, row in enumerate(rows, 1):
        story.append(Paragraph(f"<b>Sentencia {i}</b>", bold))
        data = [
            ["Fecha", row.get("Fecha", "")],
            ["Tribunal", row.get("Tribunal", "")],
            ["Ciudad", row.get("Ciudad", "")],
            ["Artículo", row.get("Artículo", "")],
            ["Fallo", row.get("Fallo", "")],
            ["Cita TS", row.get("Cita_TS", "")],
            ["Enlace", row.get("Enlace", "")],
        ]
        table = Table(data, colWidths=[80, 420])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.whitesmoke),
                    ("TEXTCOLOR", (0, 0), (-1, -1), colors.black),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 8))
        resumen = (row.get("Resumen", "") or "").replace("\n", "<br/>")
        story.append(Paragraph(f"<b>Resumen:</b> {resumen}", normal))
        story.append(Spacer(1, 18))
        if i % 4 == 0:
            story.append(PageBreak())
    story.append(Spacer(1, 10))
    story.append(
        Paragraph(
            "<i>Generado automáticamente por Juris-Assistant – Sistema de análisis de jurisprudencia.</i>",
            styles["Italic"],
        )
    )
    doc.build(story)
    print(f" PDF generado en: {output_path}")