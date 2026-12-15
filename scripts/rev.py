import runpy,re,pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.worksheet.datavalidation import DataValidation
g=runpy.run_path('cls.py',run_name='x');d=g['d'];n=g['n']
pf=d[d['Tipo cliente']=='PF'].copy()
pf['t']=pf['Título'].map(lambda s:'' if pd.isna(s) else re.sub(r'\s+',' ',n(s)).strip(' .'))
BIZ=r'\b(PIS|COFINS|ICMS|IPI|IRPJ|CSLL|SAT|RAT|FINSOCIAL|PRO.?LABORE|SALARIO EDUCACAO|INCRA|CONTRIBUICAO DE TERCEIROS|SISTEMAS E TERCEIROS|SIMPLES|CIDE|SELETIVIDADE|PPE|SINCOR|ANP|FGTS - MULTA 10%|SISCOMEX|INSS - (VERBAS|FOLHA|RETENCAO|HORAS)|REAJUSTE (DA )?TABELA SUS|LUCRO|ICMS)\b'
NAMEHINT=r'\b(FIRMA INDIVIDUAL|DESTILARIA|MOTORS|MERCADORIAS|INVESTIMENTOS|IMOBILIARIOS|INTERCLINICA|COMERCIANTE|EMPRESARIO|MEI|TRANSDIESEL|PERFUMARIA|ARMAZEM|OFICINA|DISTRIB|REPRESENT|MALHAS|TELEVISAO|SCHOOL|FACIL)\b'
INIT=r'^([A-Z]\.? ){1,3}[A-Z]{3,}'   # ex.: "E B CARDOSO", "M A COIMBRA"
pf['_n']=pf['Cliente principal'].map(n)
pf['biz']=pf['t'].str.contains(BIZ)
rows=[]
for cli,gr in pf.groupby('Cliente principal'):
  nm=gr['_n'].iloc[0]; mot=[]
  if re.search(NAMEHINT,nm): mot.append('Nome tem termo de empresa')
  if re.match(INIT,nm): mot.append('Nome em iniciais + sobrenome (padrão de firma individual)')
  nb=int(gr['biz'].sum())
  if nb: mot.append(f'{nb} processo(s) em tese tributária/empresarial')
  tv=gr['t'][gr['t']!=''].value_counts()
  rows.append(dict(Cliente=cli,Registros=len(gr),Ativos=int((gr['Status']=='Ativo').sum()),
    Teses='; '.join(f'{k} ({v})' for k,v in tv.head(4).items()) or '(sem título)',
    Motivo=' | '.join(mot),prio=(2 if re.search(NAMEHINT,nm) else 0)+(1 if mot else 0),nb=nb))
r=pd.DataFrame(rows)
rev=r[r.Motivo!=''].sort_values(['prio','nb','Registros'],ascending=False)
rest=r[r.Motivo==''].sort_values('Registros',ascending=False)
print(len(r),len(rev),rev.Registros.sum(),len(rest),rest.Registros.sum())
print(rev.head(15)[['Cliente','Registros','Motivo']].to_string())
# thesis overview of the rest
rt=pf[pf['Cliente principal'].isin(rest.Cliente)]['t'].replace('', '(sem título)').value_counts()
wb=Workbook();F='Arial';H=Font(name=F,bold=True,color='FFFFFF');HF=PatternFill('solid',fgColor='1F3864');B=Font(name=F,size=10)
Y=PatternFill('solid',fgColor='FFF2CC')
def put(ws,df,cols,widths,decision=False):
  hdrs=cols+(['Sua decisão'] if decision else [])
  for j,c in enumerate(hdrs,1):
    x=ws.cell(1,j,c);x.font=H;x.fill=HF;x.alignment=Alignment(wrap_text=True,vertical='center')
    ws.column_dimensions[chr(64+j)].width=(widths+[16])[j-1]
  for i,rw in enumerate(df[cols].itertuples(index=False),2):
    for j,v in enumerate(rw,1):
      c=ws.cell(i,j,v);c.font=B;c.alignment=Alignment(wrap_text=(j in(4,5)),vertical='top')
    if decision: ws.cell(i,len(hdrs)).fill=Y; ws.cell(i,len(hdrs)).font=B
  if decision:
    dv=DataValidation(type='list',formula1='"PF,PJ,Município,Excluir"',allow_blank=True);ws.add_data_validation(dv)
    L=chr(64+len(hdrs));dv.add(f'{L}2:{L}{ws.max_row}')
  ws.freeze_panes='A2';ws.auto_filter.ref=f'A1:{chr(64+len(hdrs))}{ws.max_row}'
w1=wb.active;w1.title='Revisar - prováveis empresas'
put(w1,rev,['Cliente','Registros','Ativos','Teses','Motivo'],[48,10,8,70,45],True)
w2=wb.create_sheet('PF - demais clientes')
put(w2,rest,['Cliente','Registros','Ativos','Teses'],[48,10,8,80],True)
w3=wb.create_sheet('PF - teses mais comuns')
for j,(c,w) in enumerate([('Tese',60),('Registros',12)],1):
  x=w3.cell(1,j,c);x.font=H;x.fill=HF;w3.column_dimensions[chr(64+j)].width=w
for k,v in rt.items(): w3.append([k,int(v)])
for row in w3.iter_rows(min_row=2):
  for c in row: c.font=B
w3.freeze_panes='A2'
wb.save('out/Revisao clientes PF.xlsx')
