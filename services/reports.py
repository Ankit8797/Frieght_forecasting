"""PDF (reportlab) and CSV exports. Every report states engine labels and DEMO/VERIFIED mode."""
import io, datetime as dt
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

def _tbl(df, widths=None):
    data = [list(map(str, df.columns))] + [[(f"{v:,.2f}" if isinstance(v, float) else str(v)) for v in r] for r in df.values.tolist()]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B1F3A")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                           ("GRID", (0, 0), (-1, -1), 0.25, colors.grey), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")])]))
    return t

def build_pdf(sections):
    """sections: list of (title, text | DataFrame | None)."""
    buf = io.BytesIO(); ss = getSampleStyleSheet(); doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    el = [Paragraph("CargoPilot - Procurement & Chartering Report", ss["Title"]), Paragraph(f"Generated {dt.datetime.now():%Y-%m-%d %H:%M}. Freight series is a public-index PROXY, not route S8_58.", ss["Normal"]), Spacer(1, 10)]
    for title, body in sections:
        el.append(Paragraph(title, ss["Heading2"]))
        if isinstance(body, pd.DataFrame): el.append(_tbl(body))
        elif body: el.append(Paragraph(str(body).replace("\n", "<br/>"), ss["BodyText"]))
        el.append(Spacer(1, 8))
    doc.build(el); return buf.getvalue()

def to_csv(df): return df.to_csv(index=False).encode()
