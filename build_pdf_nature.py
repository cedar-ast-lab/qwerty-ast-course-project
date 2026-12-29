"""Generate a Nature-inspired Chinese course-paper PDF (ReportLab required)."""
from pathlib import Path
from xml.sax.saxutils import escape
import re
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, FrameBreak, NextPageTemplate, PageBreak
from reportlab.lib import colors
import pypdfium2 as pdfium
root=Path(__file__).parent
pdfmetrics.registerFont(TTFont('Song','C:/Windows/Fonts/simsun.ttc',subfontIndex=0))
pdfmetrics.registerFont(TTFont('Hei','C:/Windows/Fonts/simhei.ttf'))
W,H=595.28,841.89
margin=38; gap=20; cw=(W-2*margin-gap)/2
body=ParagraphStyle('body',fontName='Song',fontSize=9,leading=13.3,spaceAfter=6,wordWrap='CJK',splitLongWords=True)
h1=ParagraphStyle('h1',parent=body,fontName='Hei',fontSize=11,leading=15,spaceBefore=11,spaceAfter=5,keepWithNext=True)
h2=ParagraphStyle('h2',parent=h1,fontSize=9.5,leading=13.5,spaceBefore=7,spaceAfter=4)
title=ParagraphStyle('title',parent=body,fontName='Hei',fontSize=23,leading=30,spaceAfter=11)
meta=ParagraphStyle('meta',parent=body,fontSize=9,leading=14,spaceAfter=5)
summary=ParagraphStyle('summary',parent=body,fontName='Hei',fontSize=9.3,leading=14,spaceAfter=6)
cell=ParagraphStyle('cell',parent=body,fontSize=7.5,leading=10.5,spaceAfter=0)
ref=ParagraphStyle('ref',parent=body,fontSize=7.8,leading=11,spaceAfter=5)

def text(s):
    s=escape(s)
    return re.sub(r'\[(\d+)\]',r'<super>\1</super>',s)

def furniture(canvas,doc):
    canvas.saveState()
    canvas.setFillColor(colors.black)
    canvas.setFont('Hei',10)
    canvas.drawString(margin,H-28,'ARTICLE')
    canvas.setFont('Song',7.5)
    canvas.drawRightString(W-margin,H-28,'Python AST static analysis')
    canvas.setStrokeColor(colors.HexColor('#999999')); canvas.setLineWidth(.35)
    canvas.line(margin,35,W-margin,35)
    canvas.setFont('Song',7.2)
    canvas.drawString(margin,23,'qwerty AST')
    canvas.drawRightString(W-margin,23,str(doc.page))
    canvas.restoreState()

# Full-width opening followed by two balanced-width text columns.
first_bottom=H-280
frames1=[Frame(margin,first_bottom,W-2*margin,230,id='opening',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0),
         Frame(margin,48,cw,first_bottom-60,id='first-left',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0),
         Frame(margin+cw+gap,48,cw,first_bottom-60,id='first-right',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)]
frames2=[Frame(margin,48,cw,H-100,id='left',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0),
         Frame(margin+cw+gap,48,cw,H-100,id='right',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)]
doc=BaseDocTemplate(str(root/'docs/课程报告_Nature风格.pdf'),pagesize=(W,H),title='基于 Python AST 的代码质量静态分析工具设计与实现',author='qwerty AST contributors')
doc.addPageTemplates([PageTemplate(id='first',frames=frames1,onPage=furniture),PageTemplate(id='body',frames=frames2,onPage=furniture)])
source=(root/'docs/课程报告.md').read_text(encoding='utf-8')
abstract=source.split('## 摘要\n',1)[1].split('关键词',1)[0].strip()
content=[NextPageTemplate('body'),Paragraph('基于 Python AST 的代码质量<br/>静态分析工具设计与实现',title),
         Paragraph('qwerty AST contributors',ParagraphStyle('author',parent=meta,fontName='Hei',fontSize=11,leading=17)),
         
         Paragraph(text(abstract),summary),FrameBreak()]
lines=source.split('## 1 绪论',1)[1].splitlines()
lines.insert(0,'## 1 绪论')
i=0; table_no=0; refs=False
while i<len(lines):
    line=lines[i]
    if line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].startswith('|'):
            parts=[s.strip() for s in lines[i].strip('|').split('|')]
            if not all(set(s)<=set('- :') for s in parts): rows.append([Paragraph(text(s),cell) for s in parts])
            i+=1
        table_no+=1
        names={1:'检查规则与人工复核重点',2:'测试覆盖与运行结果',3:'五个标准库模块的扫描统计'}
        content.append(Paragraph(f'表 {table_no} | {names[table_no]}',h2))
        n=len(rows[0]); fractions={3:[.18,.62,.20],4:[.16,.47,.37],5:[.25,.21,.18,.18,.18]}[n]
        t=Table(rows,colWidths=[cw*f for f in fractions],repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('LINEABOVE',(0,0),(-1,0),.75,colors.black),('LINEBELOW',(0,0),(-1,0),.4,colors.black),('LINEBELOW',(0,-1),(-1,-1),.65,colors.black),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        content.extend([t,Spacer(1,5)]); continue
    if line.startswith('## '):
        heading=line[3:]; refs=heading=='参考文献'
        if refs: content.append(PageBreak())
        if heading.startswith('附录'): content.append(FrameBreak())
        content.append(Paragraph(escape(heading),h1))
    elif line.startswith('### '): content.append(Paragraph(escape(line[4:]),h2))
    elif line.strip():
        if refs:
            # Bibliography numbering remains on the baseline.
            content.append(Paragraph(escape(line),ref))
        else: content.append(Paragraph(text(line),body))
    i+=1
doc.build(content)
import shutil
shutil.copyfile(root/'docs/课程报告_Nature风格.pdf',root/'docs/课程报告.pdf')
pdf=pdfium.PdfDocument(str(root/'docs/课程报告_Nature风格.pdf'))
qa=root/'qa/nature'; qa.mkdir(parents=True,exist_ok=True)
for i,page in enumerate(pdf): page.render(scale=1.8).to_pil().save(qa/f'page-{i+1}.png')
print('Pages:',len(pdf))

