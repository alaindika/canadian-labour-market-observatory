from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter

ROOT=Path(__file__).resolve().parents[1]
for stem in ['Analytical_Brief_EN','Note_Analytique_FR']:
    text=(ROOT/'reports'/f'{stem}.md').read_text()
    story=[]
    for block in text.split('\n\n'):
        block=block.strip()
        if not block:continue
        if block.startswith('# '):size,leading,space,color=17,20,10,'#15334e';block=block[2:]
        elif block.startswith('## '):size,leading,space,color=11,14,5,'#087f8c';block=block[3:]
        else:size,leading,space,color=11,14,7,'#243b4b'
        block=block.replace('- ','',1) if block.startswith('- ') else block
        style=ParagraphStyle('p',fontName='Times-Roman',fontSize=size,leading=leading,spaceAfter=space,textColor=HexColor(color))
        story.append(Paragraph(escape(block).replace('\n','<br/>'),style))
    doc=SimpleDocTemplate(str(ROOT/'reports'/f'{stem}.pdf'),pagesize=letter,leftMargin=54,rightMargin=54,topMargin=40,bottomMargin=40,title=stem.replace('_',' '),author='Alain Dika')
    doc.build(story)
print('Exported two analytical PDFs')
