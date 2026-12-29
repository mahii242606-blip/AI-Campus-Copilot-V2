from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

def make_pdf(text):
    buffer=BytesIO(); styles=getSampleStyleSheet()
    story=[Paragraph('AI Campus Copilot | Study Notes',styles['Title']),Spacer(1,12)]
    for line in text.splitlines():
        # Standard PDF fonts support Latin text; preserve other scripts in Markdown export.
        line=line.encode('cp1252',errors='replace').decode('cp1252')
        if line.strip(): story.append(Paragraph(escape(line),styles['BodyText']))
        else: story.append(Spacer(1,6))
    SimpleDocTemplate(buffer,pagesize=A4).build(story)
    return buffer.getvalue()
