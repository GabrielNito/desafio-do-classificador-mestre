"""Gera os PDFs acadêmicos a partir dos Markdown e dos artefatos locais."""

import argparse
import csv
from html import escape
from pathlib import Path
import re

from matplotlib import get_data_path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
PAPER = colors.HexColor("#f6f8f2")
INK = colors.HexColor("#17312d")
MUTED = colors.HexColor("#475d55")
ACCENT = colors.HexColor("#1b6456")
LINE = colors.HexColor("#c9d8d0")
WIDTH, HEIGHT = A4
MARGIN = 48
CONTENT = WIDTH - MARGIN * 2


def styles():
    directory = Path(get_data_path()) / "fonts" / "ttf"
    for name, file in [("DV", "DejaVuSans.ttf"), ("DV-Bold", "DejaVuSans-Bold.ttf"), ("DV-Italic", "DejaVuSans-Oblique.ttf")]:
        pdfmetrics.registerFont(TTFont(name, str(directory / file)))
    pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-Bold", italic="DV-Italic", boldItalic="DV-Bold")
    base = dict(fontName="DV", textColor=INK)
    return {
        "h1": ParagraphStyle("Title", **{**base, "fontName": "DV-Bold"}, fontSize=23, leading=28, spaceAfter=16, keepWithNext=True),
        "h2": ParagraphStyle("Section", **{**base, "fontName": "DV-Bold"}, fontSize=15, leading=19, spaceBefore=14, spaceAfter=8, keepWithNext=True),
        "h3": ParagraphStyle("Subsection", **{**base, "fontName": "DV-Bold"}, fontSize=11, leading=15, spaceBefore=9, spaceAfter=5, keepWithNext=True),
        "body": ParagraphStyle("Text", **base, fontSize=9.2, leading=14, spaceAfter=8),
        "list": ParagraphStyle("List", **base, fontSize=9.2, leading=14, leftIndent=14, firstLineIndent=-12, spaceAfter=5),
        "cell": ParagraphStyle("Table", **base, fontSize=7.8, leading=11.2),
        "caption": ParagraphStyle("Caption", fontName="DV-Italic", textColor=MUTED, fontSize=8.4, leading=11, alignment=TA_CENTER, spaceAfter=11),
        "cover": ParagraphStyle("Cover", **{**base, "fontName": "DV-Bold"}, fontSize=34, leading=42, alignment=TA_CENTER, spaceAfter=18),
        "center": ParagraphStyle("Center", **base, fontSize=12, leading=20, alignment=TA_CENTER, spaceAfter=12),
    }


def inline(raw):
    raw = raw.replace("—", "-").replace("–", "-").replace("−", "-").replace("‑", "-")
    value = escape(raw, quote=False)
    value = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link, value)
    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"`([^`]+)`", r"<font color='#1b6456'>\1</font>", value)
    return value


def _link(match):
    label, url = match.groups()
    if url.startswith(("https://", "http://")):
        return f'<link href="{escape(url, quote=True)}" color="#1b6456">{label}</link>'
    return label


def rows_csv(name):
    with (ROOT / "artifacts" / "metrics" / f"{name}.csv").open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def table_md(headings, rows):
    lines = [headings, ["---"] * len(headings), *rows]
    return "\n".join("| " + " | ".join(map(str, row)) + " |" for row in lines)


def fmt(value, digits=4):
    return f"{float(value):.{digits}f}".replace(".", ",")


def report_tables():
    metrics = rows_csv("metricas")
    names = {"dummy": "Baseline", "knn": "KNN", "logistica": "Reg. Logística", "arvore": "Árvore",
             "random_forest": "Random Forest", "svm": "SVM RBF", "naive_bayes": "GaussianNB"}
    fields = ["accuracy", "precision", "recall", "f1", "balanced_accuracy", "roc_auc", "average_precision"]
    return {
        "[[METRICAS]]": table_md(
            ["Modelo", "Acur.", "Precisão", "Recall", "F1", "Acur. bal.", "ROC-AUC", "AP"],
            [[names[m["model"]], *(fmt(m[field]) for field in fields)] for m in metrics],
        ),
        "[[TEMPOS]]": table_md(
            ["Modelo", "F1 treino", "F1 CV ± DP", "Busca (s)", "Ajuste (s)", "Inferência (s)"],
            [[names[m["model"]], fmt(m["train_f1"]), fmt(m["cv_f1_mean"]) + " ± " + fmt(m["cv_f1_std"]),
              fmt(m["search_seconds"], 3), fmt(m["fit_seconds"]), fmt(m["predict_seconds"])] for m in metrics],
        ),
        "[[MATRIZES]]": table_md(
            ["Modelo", "VN", "FP", "FN", "VP"],
            [[names[m["model"]], *(m[field] for field in ("tn", "fp", "fn", "tp"))] for m in metrics],
        ),
    }


def table_flow(block, st):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in block]
    rows = [r for r in rows if not all(re.fullmatch(r"[-: ]+", c) for c in r)]
    count = len(rows[0])
    if count > 5:
        widths = [CONTENT * .22] + [CONTENT * .78 / (count - 1)] * (count - 1)
    elif count == 3:
        widths = [CONTENT * .24, CONTENT * .40, CONTENT * .36]
    else:
        widths = [CONTENT / count] * count
    cells = [[Paragraph(("<b>" + inline(cell) + "</b>") if idx == 0 else inline(cell), st["cell"])
              for cell in row] for idx, row in enumerate(rows)]
    table = Table(cells, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#deebe1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PAPER]),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, ACCENT), ("LINEBELOW", (0, 1), (-1, -1), 0.3, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return [table, Spacer(1, 10)]


def parse(source, st, directory):
    blocks = source.splitlines()
    flow = []
    i = 0
    while i < len(blocks):
        line = blocks[i].strip()
        i += 1
        if not line:
            continue
        if line == "<!-- page -->":
            flow.append(PageBreak())
        elif line.startswith("|"):
            group = [line]
            while i < len(blocks) and blocks[i].startswith("|"):
                group.append(blocks[i])
                i += 1
            flow.extend(table_flow(group, st))
        elif line.startswith("#"):
            heading, value = line.split(" ", 1)
            flow.append(Paragraph(inline(value), st[f"h{min(len(heading), 3)}"]))
        elif line.startswith("!["):
            match = re.fullmatch(r"!\[([^\]]+)\]\(([^)]+)\)", line)
            caption, path = match.groups()
            image_path = (directory / path).resolve()
            iw, ih = ImageReader(str(image_path)).getSize()
            max_height = 170 if image_path.stem == "avaliacao_treino_cv_teste" else 295
            scale = min(CONTENT / iw, max_height / ih)
            image = Image(str(image_path), width=iw * scale, height=ih * scale)
            flow.append(KeepTogether([Spacer(1, 5), image, Paragraph(inline(caption), st["caption"])]))
        elif re.match(r"(- |\d+\. )", line):
            display = "• " + line[2:] if line.startswith("- ") else line
            flow.append(Paragraph(inline(display), st["list"]))
        else:
            paragraph = [line]
            while i < len(blocks) and blocks[i].strip() and not blocks[i].startswith(("#", "|", "!", "-", "<")):
                paragraph.append(blocks[i].strip())
                i += 1
            flow.append(Paragraph(inline(" ".join(paragraph)), st["body"]))
    return flow


def cover(st):
    return [
        Spacer(1, 132), Paragraph("FATEC<br/>APRENDIZAGEM DE MÁQUINA", st["center"]),
        Spacer(1, 45), Paragraph("O Desafio do<br/>Classificador Mestre", st["cover"]),
        Paragraph("Relatório final de classificação de churn", st["center"]),
        Spacer(1, 50),
        Paragraph("<b>Grupo 01</b><br/>Apolo, Nicolas, Caio, Gabriel e Jonatas", st["center"]),
        Spacer(1, 80), Paragraph("4 de dezembro de 2026", st["center"]), PageBreak(),
    ]


def generate(input_file, output, st, *, report=False):
    title = "Relatório final" if report else "Guia de estudos"
    text = input_file.read_text(encoding="utf-8")
    if report:
        for token, replacement in report_tables().items():
            text = text.replace(token, replacement)
    assert "[[" not in text

    def furniture(canvas, doc):
        canvas.setTitle(f"{title} - O Desafio do Classificador Mestre")
        canvas.setAuthor("Grupo 01 - Aprendizagem de Máquina - Fatec")
        if report and doc.page == 1:
            return
        canvas.setStrokeColor(LINE)
        canvas.line(MARGIN, 44, WIDTH - MARGIN, 44)
        canvas.setFillColor(MUTED)
        canvas.setFont("DV", 8)
        canvas.drawString(MARGIN, 30, f"{title}  /  Grupo 01")
        canvas.drawRightString(WIDTH - MARGIN, 30, str(doc.page))

    flow = parse(text, st, input_file.parent)
    doc = SimpleDocTemplate(
        str(output), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=46, bottomMargin=58, allowSplitting=True,
    )
    doc.build((cover(st) if report else []) + flow, onFirstPage=furniture, onLaterPages=furniture)
    print(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deliverable", choices=["all", "guide", "report"], nargs="?", default="all")
    args = parser.parse_args()
    st = styles()
    if args.deliverable in {"all", "guide"}:
        generate(ROOT / "docs/guia-de-estudos.md", ROOT / "docs/guia-de-estudos.pdf", st)
    if args.deliverable in {"all", "report"}:
        generate(ROOT / "reports/relatorio_final.md", ROOT / "reports/relatorio_final.pdf", st, report=True)


if __name__ == "__main__":
    main()
