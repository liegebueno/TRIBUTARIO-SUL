# Gera os dois PDFs no modelo do escritório (Diagnóstico + Consultas registradas) a partir de um spec JSON.
import json, sys, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
L='/usr/share/fonts/truetype/liberation/'
pdfmetrics.registerFont(TTFont('Lib', L+'LiberationSans-Regular.ttf')); pdfmetrics.registerFont(TTFont('LibB', L+'LiberationSans-Bold.ttf')); pdfmetrics.registerFont(TTFont('LibI', L+'LiberationSans-Italic.ttf'))
from reportlab.lib.fonts import addMapping
addMapping('Lib',0,0,'Lib'); addMapping('Lib',1,0,'LibB'); addMapping('Lib',0,1,'LibI'); addMapping('Lib',1,1,'LibB')
AZ=colors.HexColor('#1F3864'); CZ=colors.HexColor('#EEF2F7'); LN=colors.HexColor('#C9D1DC')
st=lambda **k: ParagraphStyle('x', **{**dict(fontName='Lib', fontSize=9.5, leading=12.5), **k})
DATE=st(alignment=2, textColor=colors.HexColor('#555555'), fontSize=9)
TIT=st(fontName='LibB', fontSize=16, leading=20, textColor=AZ, spaceAfter=2)
SUB=st(fontName='LibB', fontSize=11.5, leading=15, spaceAfter=6)
SEC=st(fontName='LibB', fontSize=11, leading=14, textColor=AZ, spaceBefore=10, spaceAfter=5)
TX=st(); TXS=st(fontSize=8.5, leading=11, textColor=colors.HexColor('#444444'))
TH=st(fontName='LibB', fontSize=9, textColor=colors.white)
def footer(c, d):
    c.saveState(); c.setFont('LibB', 8.5); c.setFillColor(AZ)
    c.drawCentredString(A4[0]/2, 12*mm, 'WWW.MONTEIRO.ADV.BR'); c.restoreState()
def doc(path): return SimpleDocTemplate(path, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm, topMargin=16*mm, bottomMargin=22*mm)
def materias(rows):
    data=[[Paragraph('MATÉRIA',TH), Paragraph('RESUMO',TH)]]
    for r in rows:
        resumo=[Paragraph(r['resumo'],TX)]
        if r.get('obs'): resumo.append(Paragraph('<b>OBSERVAÇÃO:</b> '+r['obs'],TXS))
        data.append([Paragraph('<b>'+r['materia']+'</b>',TX), resumo])
    t=Table(data, colWidths=[52*mm, None], repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),AZ),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,1),(-1,-1),0.5,LN),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,CZ]),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    return t
def build(spec, outdir):
    s=json.load(open(spec, encoding='utf-8')); cnpj=s['cnpj_arquivo']
    # Diagnóstico / oportunidades
    E=[Paragraph(s['data'],DATE), Paragraph('DIAGNÓSTICO',TIT), Paragraph(s['nome'],SUB)]
    cad=[[Paragraph('<b>'+k+':</b> '+v,TX)] for k,v in s['cadastro']]
    E.append(Table(cad, colWidths=[None], style=[('LEFTPADDING',(0,0),(-1,-1),0),('TOPPADDING',(0,0),(-1,-1),1),('BOTTOMPADDING',(0,0),(-1,-1),1)]))
    if s.get('nota'):
        n=Table([[Paragraph(s['nota'],TX)]], colWidths=[None]); n.setStyle(TableStyle([('BOX',(0,0),(-1,-1),0.8,colors.HexColor('#BF8700')),('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#FFF8E5')),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
        E+= [Spacer(1,8), n]
    for titulo, rows in s['secoes']:
        E+=[Paragraph(titulo,SEC), materias(rows)]
    doc(os.path.join(outdir, f'oportunidades-{cnpj}.pdf')).build(E, onFirstPage=footer, onLaterPages=footer)
    # Consultas registradas
    C=[Paragraph(s['data'],DATE), Paragraph('CONSULTAS REGISTRADAS',TIT), Paragraph(s['nome']+' - '+cnpj,SUB)]
    hd=['TESE','STATUS','DECISÃO','NÚMERO DA AÇÃO','DATA DA AÇÃO','ESCRITÓRIO']
    TC=st(fontSize=8, leading=10.5); THC=st(fontName='LibB', fontSize=8, leading=10, textColor=colors.white)
    data=[[Paragraph(h,THC) for h in hd]]+[[Paragraph(str(x),TC) for x in r] for r in s['consultas']]
    t=Table(data, colWidths=[40*mm,16*mm,19*mm,49*mm,19*mm,None], repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),AZ),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,1),(-1,-1),0.5,LN),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,CZ]),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4)]))
    C.append(t)
    if s.get('nota_consultas'): C+=[Spacer(1,8), Paragraph(s['nota_consultas'],TXS)]
    doc(os.path.join(outdir, f'consultas-{cnpj}.pdf')).build(C, onFirstPage=footer, onLaterPages=footer)
if __name__=='__main__': build(sys.argv[1], sys.argv[2])
