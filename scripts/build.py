import runpy,re,pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
g=runpy.run_path('cls.py',run_name='x');d=g['d'];n=g['n']
_r=pd.read_excel('in2/rev.xlsx',sheet_name=None)
keep=set(_r['Revisar - prováveis empresas']['Cliente'])|set(_r['PF - demais clientes'].query("`Sua decisão`=='PJ'")['Cliente'])
m=d['Cliente principal'].isin(keep)&(d['Tipo cliente']=='PF'); print('PF->PJ',m.sum())
d.loc[m,'Tipo cliente']='PJ/Entidade'; d.loc[m,'Revisado']='Sim'
d['_p']=d['Pasta'].astype(str).str.strip(); d['_root']=d['_p'].str.split('/').str[0].str.strip()
roots=d[d['_p']==d['_root']].drop_duplicates('_root').set_index('_root')['Título']
b=d['Título'].isna()
d['Título usado']=d['Título']; d.loc[b,'Título usado']=d.loc[b,'_root'].map(roots)
d['Tese herdada']=b & d['Título usado'].notna()
key=lambda s:'' if pd.isna(s) else re.sub(r'[^A-Z0-9]','',n(s))
d['k']=d['Título usado'].map(key)
A={'EXCLUSAODOICMSDABASEDECALCULODOPISEDACOFINS':'PISCOFINSEXCLUSAODOICMS','PISCOFINSEXCLUSAOICMS':'PISCOFINSEXCLUSAODOICMS',
'ICMSSUBSTITUICAOTRIBUTARIA':'ICMSST','ICMSSTART165CTN':'ICMSSTART165','ICMSART165CTN':'ICMSSTART165',
'RECLAMATORIATRABALHISTA':'RECLAMACAOTRABALHISTA','ACAOTRABALHISTA':'RECLAMACAOTRABALHISTA','TRABALHISTA':'RECLAMACAOTRABALHISTA',
'REAJUSTEDATABELASUS':'REAJUSTETABELASUS','PISECOFINSMONOFASICO':'PISCOFINSMONOFASICO','PISCOFINSEXCLUSAOISS':'PISCOFINSEXCLUSAODOISS',
'PISCOFINSLC192':'PISCOFINSLCNO1922022','PISCOFINSLC1922022':'PISCOFINSLCNO1922022','LIBERACAODEMERCADORIA':'LIBERACAODEMERCADORIAS','EXECUCAOFISCAL':'ACAODEEXECUCAOFISCAL',
'IPIPAUTA':'IPIPAUTAFISCAL','IPIDESCONTOS':'IPIDESCONTOSINCONDICIONAIS','ACAODEEXECUCAODETITULOEXECUTIVOEXTRAJUDICIAL':'ACAODEEXECUCAODETITULOEXTRAJUDICIAL',
'TITULOEXTRAJUDICIAL':'ACAODEEXECUCAODETITULOEXTRAJUDICIAL','PISCOFINSLEI971898':'PISCOFINSRECEITASFINANCEIRASLEI97181998','INSSPROLABORE':'PROLABORE',
'INDEFINIDO':'','ICMSPAUTA':'ICMSPAUTAFISCAL','PISCOFINSPPE':'PPE'}
d['k']=d['k'].map(lambda k:A.get(k,k))
# also print near-dup check for PJ
pj=d[d['Tipo cliente']=='PJ/Entidade'].copy()
lab={}
for k,grp in pj.groupby('k'):
  if k=='': continue
  v=grp['Título usado'].map(lambda s:re.sub(r'\s+',' ',n(s).replace('–','-')).strip(' .;,')).value_counts()
  lab[k]=v.index[0]
pj['Tese']=pj['k'].map(lab).fillna('SEM TESE INFORMADA')
cnt=pj[pj.k!='']['k'].value_counts()
TH=50
big=cnt[cnt>=TH].index.tolist()
pj['Aba']=pj['k'].map(lambda k:'Sem tese' if k=='' else (k if k in big else 'Outras teses'))
print(len(big),cnt[cnt>=TH].sum(),'outras',(pj.Aba=='Outras teses').sum(),'sem',(pj.Aba=='Sem tese').sum())
cols=['Pasta','Tipo','Data da distribuição','Número do processo','Ação','Cliente principal','Posição do cliente','Contrário principal','Vara/turma','Órgão','Status','Tese','Título','Tese herdada','Escritório responsável','Contingência','Responsável principal','UF','Cidade']
pj['Título']=pj['Título'].fillna('')
pj['Tese herdada']=pj['Tese herdada'].map({True:'Sim',False:''})
pj['_d']=pd.to_datetime(pj['Data da distribuição'],format='%d/%m/%Y',errors='coerce')
pj['Data da distribuição']=pj['_d']
hdr={'Título':'Título original','Tese herdada':'Tese herdada do processo principal'}
def tabname(s,used):
  t=re.sub(r'[\[\]\:\*\?/\\]','-',s)[:31].strip(" -'")
  base=t;i=2
  while t.upper() in used: t=(base[:28]+f' {i}');i+=1
  used.add(t.upper());return t
wb=Workbook();F='Arial'
H=Font(name=F,bold=True,color='FFFFFF');HF=PatternFill('solid',fgColor='1F3864');B=Font(name=F,size=10)
W={'Pasta':16,'Tipo':10,'Data da distribuição':12,'Número do processo':26,'Ação':24,'Cliente principal':40,'Posição do cliente':14,'Contrário principal':34,'Vara/turma':22,'Órgão':30,'Status':10,'Tese':34,'Título':30,'Tese herdada':12,'Escritório responsável':30,'Contingência':12,'Responsável principal':26,'UF':6,'Cidade':16}
def sheet(ws,df):
  for j,c in enumerate(cols,1):
    x=ws.cell(1,j,hdr.get(c,c));x.font=H;x.fill=HF;x.alignment=Alignment(wrap_text=True,vertical='center')
    ws.column_dimensions[get_column_letter(j)].width=W[c]
  for r in df[cols].itertuples(index=False):
    ws.append([None if (isinstance(v,float) and pd.isna(v)) or v is pd.NaT else v for v in r])
  di=cols.index('Data da distribuição')+1
  for row in ws.iter_rows(min_row=2):
    for c in row: c.font=B
    row[di-1].number_format='DD/MM/YYYY'
  ws.freeze_panes='A2'; ws.auto_filter.ref=f'A1:{get_column_letter(len(cols))}{ws.max_row}'
  ws.row_dimensions[1].height=30
res=wb.active;res.title='Resumo'
used={'RESUMO','BASE PJ COMPLETA','OUTRAS TESES','SEM TESE','CLASSIFICACAO CLIENTES'}
order=[k for k in cnt.index if k in big]
tabs=[(lab[k],tabname(lab[k],used),pj[pj.k==k]) for k in order]
pj=pj.sort_values(['Tese','Pasta'])
base=wb.create_sheet('Base PJ completa');sheet(base,pj)
for lbl,tn,df in tabs:
  sheet(wb.create_sheet(tn),df.sort_values('Pasta'))
o=pj[pj.Aba=='Outras teses'];sheet(wb.create_sheet('Outras teses'),o)
s=pj[pj.Aba=='Sem tese'];sheet(wb.create_sheet('Sem tese'),s)
# classification tab
cc=d.groupby(['Cliente principal','Tipo cliente']).size().reset_index(name='Qtd. registros').sort_values(['Tipo cliente','Cliente principal'])
wc=wb.create_sheet('Classificacao clientes')
for j,(c,w) in enumerate([('Cliente principal',60),('Tipo de cliente (classificação automática)',30),('Qtd. registros',14)],1):
  x=wc.cell(1,j,c);x.font=H;x.fill=HF;wc.column_dimensions[get_column_letter(j)].width=w
for r in cc.itertuples(index=False): wc.append(list(r))
for row in wc.iter_rows(min_row=2):
  for c in row: c.font=B
wc.freeze_panes='A2';wc.auto_filter.ref=f'A1:C{wc.max_row}'
# Resumo
res['A1']='Processos de clientes PJ/Entidades (exclui Pessoas Físicas, Municípios e associações de municípios) — por tese';res['A1'].font=Font(name=F,bold=True,size=14)
res['A2']='Fonte: exportação "Processos (483)". Inclui processos, recursos e incidentes de todos os status. Classificação feita pelo nome do cliente e revisada manualmente (146 prováveis empresas mantidas; demais pessoas físicas excluídas, exceto 1). Ver aba "Classificacao clientes".';res['A2'].font=Font(name=F,size=9,italic=True)
res['A3']=f'Teses com {TH}+ registros têm aba própria; as demais estão em "Outras teses". Registros sem título herdam a tese do processo principal (mesma pasta).';res['A3'].font=Font(name=F,size=9,italic=True)
hh=['Aba','Tese (padronizada)','Total','Ativos','Baixados','Suspensos','Revogados','Processos','Recursos','Incidentes']
for j,c in enumerate(hh,1):
  x=res.cell(5,j,c);x.font=H;x.fill=HF;x.alignment=Alignment(horizontal='center')
r=6
items=[(tn,lbl) for lbl,tn,_ in tabs]+[('Outras teses','(diversas — ver coluna Tese)'),('Sem tese','(sem título informado)')]
for tn,lbl in items:
  c=res.cell(r,1,tn);c.hyperlink=f"#'{tn}'!A1";c.font=Font(name=F,color='0563C1',underline='single')
  res.cell(r,2,lbl).font=B
  q=f"'{tn}'"
  res.cell(r,3,f"=COUNTA({q}!A:A)-1")
  for j,st in zip(range(4,8),['Ativo','Baixado','Suspenso','Revogado']): res.cell(r,j,f'=COUNTIF({q}!K:K,"{st}")')
  for j,tp in zip(range(8,11),['Processo','Recurso','Incidente']): res.cell(r,j,f'=COUNTIF({q}!B:B,"{tp}")')
  for j in range(3,11): res.cell(r,j).font=B; res.cell(r,j).number_format='#,##0'
  r+=1
res.cell(r,1,'TOTAL').font=Font(name=F,bold=True)
for j in range(3,11):
  L=get_column_letter(j);c=res.cell(r,j,f'=SUM({L}6:{L}{r-1})');c.font=Font(name=F,bold=True);c.number_format='#,##0'
res.cell(r+1,1,'Conferência: total da Base PJ completa').font=Font(name=F,size=9,italic=True)
c=res.cell(r+1,3,"=COUNTA('Base PJ completa'!A:A)-1");c.font=Font(name=F,size=9,italic=True);c.number_format='#,##0'
for L,w in zip('ABCDEFGHIJ',[32,55,9,9,10,10,10,10,10,10]): res.column_dimensions[L].width=w
res.freeze_panes='A6'
wb.save('out/Processos PJ por tese.xlsx')
print('tabs',len(wb.sheetnames), 'rows',len(pj))
