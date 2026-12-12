"""Render repository report/evidence into a reviewable PDF; no cloud access."""
from pathlib import Path
from html import escape
import re
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4

ROOT = Path(__file__).resolve().parent
styles = getSampleStyleSheet()
styles['Normal'].fontName = 'Times-Roman'
styles['Normal'].fontSize = 10.5
styles['Normal'].leading = 14
styles['Normal'].spaceAfter = 7
for name, size in [('Title', 18), ('Heading1', 15), ('Heading2', 12), ('Heading3', 11)]:
    styles[name].fontName = 'Times-Bold'
    styles[name].fontSize = size
    styles[name].leading = size + 4
    styles[name].textColor = colors.black
    styles[name].keepWithNext = True
styles.add(ParagraphStyle('Cell', parent=styles['Normal'], fontSize=8.4, leading=11, spaceAfter=0))
styles.add(ParagraphStyle('Figure', parent=styles['Normal'], fontSize=9, alignment=TA_CENTER))


def text(value):
    return escape(value.replace('`', '').replace('**',''))


def add_markdown(story, filename):
    lines = filename.read_text(encoding='utf-8').splitlines()
    pending, i = [], 0
    def flush():
        if pending:
            story.append(Paragraph(text(' '.join(pending)), styles['Normal']))
            pending.clear()
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith('|'):
            flush(); rows=[]
            while i < len(lines) and lines[i].strip().startswith('|'):
                row=[s.strip() for s in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r'[-: ]+',cell) for cell in row): rows.append(row)
                i+=1
            count=len(rows[0]); width=475/count
            widths=[width]*count
            if count==2: widths=[115,360]
            elif count==6: widths=[38,115,22,22,48,230]
            elif count==5: widths=[30,210,55,90,90]
            table=Table([[Paragraph(text(c),styles['Cell']) for c in row] for row in rows], colWidths=widths, repeatRows=1, hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E6E6E6')),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#B0B0B0')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
            story.extend([table,Spacer(1,10)]);continue
        if line.startswith('#'):
            flush(); level=len(line)-len(line.lstrip('#'))
            style='Title' if level==1 else 'Heading1' if level==2 else 'Heading2'
            story.append(Paragraph(text(line.lstrip('# ')),styles[style]))
        elif not line:flush()
        elif line.startswith('- '):
            flush();story.append(Paragraph(text(line[2:]),styles['Normal'],bulletText='-'))
        elif re.match(r'^\d+\. ',line):
            flush();pending.append(line)
        else:pending.append(line)
        i+=1
    flush()


def footer(canvas, doc):
    canvas.saveState();canvas.setFont('Times-Roman',9)
    canvas.drawString(60,30,'ParkFinder security activity - isolated local evidence')
    canvas.drawRightString(A4[0]-60,30,str(doc.page));canvas.restoreState()


def main():
    story=[]
    story.append(Paragraph('Architecture and trust boundaries',styles['Title']))
    story.append(Paragraph('Figure 1. Reference architecture and actual test boundary, December 12, 2026',styles['Figure']))
    flows=[['Boundary','Data flow and enforcement'],
           ['Physical site (reference)','Camera -> laptop running YOLO/OpenCV. Raw video processed locally. Camera protocol and hardening not verified in this run.'],
           ['Client / network (reference)','Detector -> HTTPS ingest API with X-API-Key; motorist -> public GET; managers and super admin -> Bearer JWT protected API.'],
           ['Cloud service (reference)','Appwrite Function API -> HTTPS TablesDB with server-side key. C1 enforces token validity; C2 validates ingest batches.'],
           ['Actual activity boundary','Synthetic cases -> real copied API main(context) -> in-memory fake TablesDB. Outbound networking blocked. No cloud/device/TLS claim.']]
    t=Table([[Paragraph(text(c),styles['Normal']) for c in row] for row in flows],colWidths=[135,340],repeatRows=1)
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.5,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.lightgrey),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)]))
    story.extend([Spacer(1,15),t,Spacer(1,15),Paragraph('The full Mermaid diagrams and asset inventory are provided in ARCHITECTURE.md. This PDF is an agent-assisted draft for team review; no student contribution or instructor verification is implied.',styles['Normal']),PageBreak()])
    add_markdown(story,ROOT/'LAB_REPORT.md')
    story.append(PageBreak())
    add_markdown(story,ROOT/'evidence/RESULTS.md')
    output=ROOT/'ParkFinder_IoT_Security_Lab_Report.pdf'
    SimpleDocTemplate(str(output),pagesize=A4,leftMargin=60,rightMargin=60,topMargin=50,bottomMargin=50).build(story,onFirstPage=footer,onLaterPages=footer)
    print(output)


if __name__ == '__main__': main()
