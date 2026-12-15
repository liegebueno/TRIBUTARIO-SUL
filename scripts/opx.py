import pandas as pd,re
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
r=pd.read_pickle('op.pkl'); b=pd.read_pickle('base3.pkl')
c=pd.read_excel('in3/col.xlsx',sheet_name='COLETIVAS (MM)',header=1).iloc[:,1:].dropna(how='all')
c.columns=['Matéria','Entidade coletiva','UF','Resumo','Retroação','Trânsito em julgado','Até quando','Empresa potencial']
a=pd.read_excel('in3/col.xlsx',sheet_name='ADMINISTRATIVAS',header=1).iloc[:,1:].dropna(how='all')
a.columns=['Matéria','Resumo','Empresa potencial']
p=b[b.Tipo=='Processo']
cli_uf=p.dropna(subset=['UF origem']).groupby('UF origem')['Cliente principal'].nunique()
def alc(row):
  e=str(row['Entidade coletiva'])
  if row.UF in('RS','SC','PR'): return 'Sim – base territorial no Sul'
  if e in('ABRADIF','Assochery'): return 'Verificar – associação nacional de concessionárias (Tema 1119: filiação posterior admitida em MS coletivo; checar alcance territorial e se a ação é MS)'
  return 'Não – base territorial fora do Sul'
c['Alcança clientes do Sul?']=c.apply(alc,axis=1)
c['Nossos clientes PJ no mesmo estado']=c.UF.map(cli_uf).fillna(0).astype(int)
for k in['Retroação','Trânsito em julgado']: c[k]=pd.to_datetime(c[k],errors='coerce')
c['Até quando']=c['Até quando'].map(lambda v: v if isinstance(v,str) else pd.to_datetime(v))
c=c.sort_values(['Alcança clientes do Sul?','UF'],key=lambda s: s.map(lambda v:{'S':0,'V':1,'N':2}.get(str(v)[0],3)) if s.name=='Alcança clientes do Sul?' else s)
FIT={'Exclusão do ICMS da base de cálculo do PIS e da Cofins':['Comércio/varejo','Indústria','Bebidas','Veículos','Combustíveis','Agro/agroindústria'],
'Exclusão do ICMS ST da base de cálculo do PIS e da Cofins':['Comércio/varejo','Veículos','Bebidas','Combustíveis'],
'Exclusão do ICMS Difal da base de cálculo do PIS e da Cofins':['Comércio/varejo','Veículos'],
'Exclusão taxa selic da base de cálculo do IRPJ e CSLL':['todos (lucro real/presumido com restituição recebida)'],
'Créditos da não cumulatividade de PIS e Cofins':['Indústria','Agro/agroindústria','Transporte','Bebidas'],
'PIS e Cofins ST':['Comércio/varejo','Veículos','Combustíveis'],
'Verbas indenizatórias':['todos com folha relevante'],'Reenquadramento da alíquota do RAT/SAT':['Indústria','Construção','Transporte','Saúde'],
'Subvenções para investimento':['Indústria','Agro/agroindústria'],'Equiparação hospitalar':['Saúde'],'Créditos presumidos da agroindústria':['Agro/agroindústria'],
'JCP':['Indústria','Comércio/varejo'],'Redução de presunção do lucro presumido':['Construção'],'Salário educação de produtor rural':['Agro/agroindústria'],
'Evaporação de combustível':['Combustíveis'],'Créditos de ICMS sobre produtos intermediários':['Indústria','Agro/agroindústria'],
'Auditoria de folha de pagamento':['todos com folha relevante'],'Consultoria em reforma tributária':['todos'],'Transação tributária federal':['todos com passivo federal'],'Ressarcimento de ICMS ST':['Combustíveis','Comércio/varejo','Bebidas','Veículos']}
vc=r.Segmento.value_counts()
def nfit(m):
  f=FIT.get(m,[]); 
  if not f: return None,''
  if f[0].startswith('todos'): return len(r),f[0]
  return int(sum(vc.get(x,0) for x in f)),', '.join(f)
_t=a['Matéria'].map(nfit); a['Clientes do Sul no perfil']=_t.str[0]; a['Segmentos do Sul que se encaixam']=_t.str[1]
a=a.sort_values('Clientes do Sul no perfil',ascending=False)
wb=Workbook();F='Arial';H=Font(name=F,bold=True,color='FFFFFF');HF=PatternFill('solid',fgColor='1F3864');B=Font(name=F,size=10)
HL=PatternFill('solid',fgColor='E2EFDA');YL=PatternFill('solid',fgColor='FFF2CC')
def sheet(ws,df,widths,datecols=(),hl=None):
  for j,col in enumerate(df.columns,1):
    x=ws.cell(1,j,col);x.font=H;x.fill=HF;x.alignment=Alignment(wrap_text=True,vertical='center');ws.column_dimensions[get_column_letter(j)].width=widths[j-1]
  for i,row in enumerate(df.itertuples(index=False),2):
    for j,v in enumerate(row,1):
      if isinstance(v,float) and pd.isna(v): v=None
      if v is pd.NaT: v=None
      cell=ws.cell(i,j,v);cell.font=B;cell.alignment=Alignment(wrap_text=True,vertical='top')
      if df.columns[j-1] in datecols: cell.number_format='DD/MM/YYYY'
    if hl:
      f=hl(row)
      if f:
        for j in range(1,len(df.columns)+1): ws.cell(i,j).fill=f
  ws.freeze_panes='A2';ws.auto_filter.ref=f'A1:{get_column_letter(len(df.columns))}{ws.max_row}';ws.row_dimensions[1].height=32
ws=wb.active;ws.title='Resumo'
nsul=(r['Coletiva transitada aproveitável'].str.startswith('Sulpetro')).sum(); nveic=(r.Segmento=='Veículos').sum()
lines=[('Oportunidades no Sul a partir das ações coletivas transitadas e das teses administrativas',True),
('',False),('1. Coletivas transitadas em julgado',True),
(f'• Só 1 das 77 coletivas tem base territorial no Sul: Sulpetro (RS) – Exclusão do ICMS da base do PIS/Cofins, trânsito em 21/10/2020, prazo para execução/habilitação até 27/07/2028. Beneficia todo o comércio varejista de combustíveis do RS não optante pelo Simples.',False),
(f'• Na nossa base, {nsul} clientes do RS do segmento de combustíveis podem aproveitar esse título (aba "Clientes do Sul"). Além deles, qualquer posto do RS fora do Simples é prospect — a lista vem da própria Sulpetro ou do cadastro de revendas da ANP.',False),
(f'• ABRADIF e Assochery (SP, Taxa SELIC no IRPJ/CSLL) são associações nacionais de concessionárias. Se a ação for MS coletivo, o Tema 1119 do STF admite execução por associado sem filiação prévia; falta verificar o alcance territorial da decisão. Temos {nveic} clientes de veículos no Sul para checar a bandeira (Ford/Chery).',False),
('• As demais 74 coletivas (ES, CE, RJ, BA, SP…) não alcançam empresas do Sul, porque sindicatos atuam só na sua base territorial.',False),
('',False),('2. A alavanca maior: os sindicatos e associações do Sul que já são clientes',True),
('• Sulpetro e Sindipetro Serra Gaúcha já têm coletivas ativas recentes (LC 192/2022, descontos varejistas, álcool anidro, adicional de 10% do presumido, PAT, seletividade). Cada vitória vira título para todos os postos da base — o mesmo modelo que gerou as coletivas da planilha.',False),
('• O Sindicato do Comércio Varejista de Bagé já tem o pacote completo de teses recentes. SETCEPAR (transporte de cargas/PR), SINMETAL/SINDIMETAL, SINBORSUL, SINDICALÇADO/RS, SERPRO/RS e SINCOFAMA/SC só têm teses antigas: são candidatos a novos MS coletivos com as teses de prioridade 1 (Exclusão do ICMS onde ainda couber, Exclusão do ISS, Insumos, Verbas indenizatórias, Custo de aquisição).',False),
('',False),('3. Teses administrativas',True),
('• O perfil do Sul (saúde, combustíveis, comércio, bebidas, veículos, indústria) casa bem com: Equiparação hospitalar (64 clientes de saúde, quase todos hoje só com Reajuste SUS), Evaporação de combustível e PIS/Cofins ST para postos, Exclusão do ICMS-ST e do Difal para comércio e concessionárias, créditos de PIS/Cofins e subvenções para indústria.',False),
('• A aba "Administrativas x Sul" conta quantos clientes do Sul se encaixam em cada matéria; a aba "Clientes do Sul" sugere as matérias por cliente, já descontando o que ele tem ajuizado.',False),
('',False),('Ressalvas',True),
('• Segmento e estado de origem são estimados pelo nome e pelos processos; a adesão a cada tese depende do regime tributário (lucro real/presumido/Simples), que a base não informa.',False),
('• Cabimento, prazos e alcance de cada título devem ser confirmados pela equipe técnica antes da abordagem.',False)]
for i,(t,bold) in enumerate(lines,1):
  x=ws.cell(i,1,t);x.font=Font(name=F,bold=bold,size=13 if i==1 else 10);x.alignment=Alignment(wrap_text=True,vertical='top')
ws.column_dimensions['A'].width=150
w2=wb.create_sheet('Coletivas transitadas')
sheet(w2,c[['Alcança clientes do Sul?','Matéria','Entidade coletiva','UF','Trânsito em julgado','Até quando','Retroação','Empresa potencial','Nossos clientes PJ no mesmo estado','Resumo']],[34,36,28,6,13,13,12,60,14,60],datecols=('Trânsito em julgado','Até quando','Retroação'),
  hl=lambda row: HL if str(row[0]).startswith('Sim') else (YL if str(row[0]).startswith('Verificar') else None))
for row in w2.iter_rows(min_row=2,min_col=6,max_col=6):
  for cell in row:
    if not isinstance(cell.value,str): cell.number_format='DD/MM/YYYY'
w3=wb.create_sheet('Clientes do Sul')
sheet(w3,r[['Cliente','UF','Segmento','Coletiva transitada aproveitável','Oportunidades administrativas sugeridas','Teses já trabalhadas','Registros','Ativos','Último ajuizamento']],[48,6,20,42,60,70,10,8,12],
  hl=lambda row: HL if row[3] else None)
w4=wb.create_sheet('Administrativas x Sul')
sheet(w4,a[['Matéria','Clientes do Sul no perfil','Segmentos do Sul que se encaixam','Empresa potencial','Resumo']],[40,12,40,60,70])
seg=r.groupby(['UF','Segmento']).size().unstack(fill_value=0)
seg['Total']=seg.sum(axis=1)
w5=wb.create_sheet('Clientes do Sul por segmento')
sd=seg.T.reset_index().rename(columns={'Segmento':'Segmento'}); sd['Total']=sd[['PR','RS','SC']].sum(axis=1); sd=sd[sd.Segmento!='Total'].sort_values('Total',ascending=False)
sheet(w5,sd[['Segmento','PR','SC','RS','Total']],[26,8,8,8,10])
wb.save('out/Oportunidades Sul - coletivas e administrativas.xlsx')
print(c['Alcança clientes do Sul?'].str[:3].value_counts()); print(a[['Matéria','Clientes do Sul no perfil']]); print(sd)
