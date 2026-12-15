import pandas as pd,re,unicodedata,json
b=pd.read_pickle('base3.pkl')
b['UF foro']=b['UF2']
b['UF2']=b['UF origem']  # a partir daqui, UF = estado de origem estimado do cliente
def n(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().upper()).strip()
FAM=[
('PIS/COFINS – Exclusão do ICMS-ST','Federal',r'EXCLUSAO DO ICMS.?ST'),
('PIS/COFINS – Exclusão do ICMS','Federal',r'(PIS|COFINS).*EXCLUSAO DO ICMS|EXCLUSAO DO ICMS DA BASE'),
('PIS/COFINS – Exclusão do ISS','Federal',r'(PIS|COFINS).*EXCLUSAO D[OA] ISS'),
('IRPJ/CSLL – Exclusão ICMS/ISS (Lei 12.973)','Federal',r'IRPJ.*EXCLUSAO'),
('PIS/COFINS – Alargamento da base (Lei 12.973)','Federal',r'ALARGAMENTO|(PIS|COFINS).*12\.?973'),
('IRPJ/CSLL – Lei 12.973','Federal',r'IRPJ.*12\.?973'),
('PIS/COFINS – Custo de aquisição (ICMS/IPI)','Federal',r'CUSTO DE AQUISICAO'),
('PIS/COFINS – Insumos','Federal',r'(PIS|COFINS).*INSUMOS'),
('PIS/COFINS – Descontos varejistas','Federal',r'DESCONTOS? VAREJIST'),
('PIS/COFINS – LC 192/2022 (combustíveis)','Federal',r'LC (NO )?192'),
('PIS/COFINS – Álcool anidro','Federal',r'ALCOOL ANIDRO'),
('PIS/COFINS – ST veículos','Federal',r'VEICULOS (NOVOS|USADOS)'),
('PIS/COFINS – Monofásico','Federal',r'MONOFASIC'),
('Taxa SELIC (IRPJ/CSLL e PIS/COFINS)','Federal',r'SELIC'),
('PIS/COFINS – Receitas/aplicações financeiras','Federal',r'RECEITAS FINANCEIRAS|APLICACOES FINANCEIRAS'),
('IRPJ/CSLL – Adicional 10% Lucro Presumido (LC 224/25)','Federal',r'LC 224|ADICIONAL (DE )?10'),
('IRPJ – Dedução PAT','Federal',r'\bPAT\b'),
('Incentivos fiscais (IRPJ/CSLL/PIS/COFINS)','Federal',r'INCENTIVOS FISCAIS'),
('Contribuição de terceiros – 20 salários mínimos','Federal',r'20 SALARIOS'),
('INSS – Verbas indenizatórias','Federal',r'INSS.*VERBAS INDENIZ'),
('INSS – Folha líquida','Federal',r'FOLHA LIQUIDA'),
('INSS – Horas extras e terço de férias','Federal',r'TERCO DE FERIAS|HORAS EXTRAS'),
('RAT – Verbas sem risco','Federal',r'SEM RISCO|SEM EXPOSICAO'),
('INSS – Reclamação trabalhista','Federal',r'INSS - RECLAMACAO'),
('Não limitação da compensação','Federal',r'LIMITACAO DA COMPENSACAO'),
('Habilitação de crédito (pós-trânsito)','Federal',r'HABILITACAO'),
('Reajuste Tabela SUS','Federal – setor saúde',r'TABELA SUS'),
('Eleitoral (partidos)','Eleitoral',r'^ELEITORAL$'),
('Crédito eleitoral (rádio/TV)','Federal – radiodifusão',r'CREDITO ELEITORAL'),
('ICMS – Seletividade (energia/telecom/combustíveis)','Estadual',r'SELETIVIDADE'),
('ICMS – Substituição tributária','Estadual',r'^ICMS.*\bST\b|SUBSTITUICAO TRIBUTARIA'),
('SINCOR (ICMS)','Estadual',r'SINCOR'),
('ISS – Base de cálculo','Municipal',r'ISS - BASE'),
('PIS/COFINS – Imunidade/ST/PPE (legado)','Federal',r'IMUNIDADE|^PPE$|PIS/COFINS - ST$'),
('Finsocial / PIS 95-98 (legado)','Federal',r'FINSOCIAL|95/98'),
('INSS – SAT/Pró-labore/Sal. educação (legado)','Federal',r'^SAT|PRO.?LABORE|SALARIO EDUCACAO'),
('IPI – Pauta/descontos incondicionais (legado)','Federal',r'^IPI'),
('Reclamação trabalhista','Trabalhista',r'^RECLAMACAO TRABALHISTA$'),
('Execução fiscal / auto de infração (defesa)','Defesa',r'EXECUCAO FISCAL|AUTO DE INFRACAO'),
]
def fam(t):
  t=n(t)
  for f,nat,r in FAM:
    if re.search(r,t): return f
  return None
b['Família']=b['Tese'].map(fam)
nat={f:x for f,x,_ in FAM}
p=b[(b.Tipo=='Processo')].copy()
SUL={'PR','SC','RS'}
p['sul']=p.UF2.isin(SUL)
rows=[]
for f,g in p[p['Família'].notna()].groupby('Família'):
  seg=g.Segmento[g.Segmento!='Outros / não identificado'].value_counts()
  s=g[g.sul]
  rows.append(dict(familia=f,natureza=nat[f],processos=len(g),clientes=g['Cliente principal'].nunique(),
    ativos=int((g.Status=='Ativo').sum()),ufs=int(g.UF2.nunique()),
    p2022=int((g.ano>=2022).sum()),p2025=int((g.ano>=2025).sum()),ano_mediano=int(g.ano.median()) if g.ano.notna().any() else None,
    top_ufs=', '.join(f'{k} ({v})' for k,v in g.UF2.value_counts().head(3).items()),
    segmentos=', '.join(f'{k} ({v})' for k,v in seg.head(2).items()) or '—',
    sul_proc=len(s),sul_cli=s['Cliente principal'].nunique(),sul_2022=int((s.ano>=2022).sum()),
    sul_ufs=', '.join(f'{k} ({v})' for k,v in s.UF2.value_counts().items()) or '—'))
t=pd.DataFrame(rows)
t['share_sul_pct']=(100*t.sul_proc/t.processos).round(1)
def tier(r):
  legacy=r.p2022==0 or r.ano_mediano<2012
  if legacy: return '4 · Não priorizar (tese madura)'
  if r.natureza.startswith('Federal') and r.p2022>=20 and r.ufs>=8: return '1 · Levar já ao Sul'
  if r.natureza in('Estadual','Municipal'): return '3 · Validar legislação local'
  if r.p2022>=8: return '2 · Testar no Sul'
  return '3 · Validar legislação local' if r.natureza!='Federal' else '2 · Testar no Sul'
t['prioridade']=t.apply(tier,axis=1)
t=t.sort_values(['prioridade','p2022'],ascending=[True,False])
pd.set_option('display.width',300)
print(t[['familia','natureza','processos','clientes','p2022','p2025','ufs','sul_proc','sul_2022','prioridade']].to_string())
origin=p[p['UF foro'].isin(['DF','BR'])]['Base da origem'].value_counts().rename_axis('base').reset_index(name='processos')
print(origin)
print('cobertura familias', t.processos.sum(), len(p))
t.to_csv('d_teses.csv',index=False)
# UF table
u=p.groupby('UF2').agg(processos=('Pasta','size'),clientes=('Cliente principal','nunique'),p2022=('ano',lambda x:int((x>=2022).sum())),ativos=('Status',lambda x:int((x=='Ativo').sum()))).reset_index().rename(columns={'UF2':'uf'})
u['regiao']=u.uf.map(lambda x:next((k for k,v in {'Sul':SUL,'Sudeste':{'SP','RJ','MG','ES'},'Nordeste':{'PE','CE','BA','PB','MA','AL','PI','RN','SE'},'Norte':{'AC','PA','AM','RO','RR','AP','TO'},'Centro-Oeste':{'DF','GO','MT','MS'}}.items() if x in v),'Outros'))
u=u.sort_values('processos',ascending=False); u.to_csv('d_ufs.csv',index=False); print(u.to_string())
# trend by year and region (2000-2026)
y=p[(p.ano>=2000)&(p.ano<=2026)].copy(); y['grupo']=y.sul.map({True:'Sul',False:'Demais UFs'})
tr=y.groupby(['ano','grupo']).size().unstack(fill_value=0).reset_index(); tr['ano']=tr.ano.astype(int).astype(str); tr.to_csv('d_anos.csv',index=False)
# South clients segments
s=p[p.sul]; sg=s.groupby('Segmento').agg(processos=('Pasta','size'),clientes=('Cliente principal','nunique')).reset_index().sort_values('processos',ascending=False)
sg.to_csv('d_sul_seg.csv',index=False); print(sg)
# national segment vs South for 2022+
k=p[p.ano>=2022].groupby('Segmento').size().rename('nacional_2022').reset_index()
k.to_csv('d_seg_nac.csv',index=False); print(k.sort_values('nacional_2022'))
# South theses (all-time) by family incl others
st=s.assign(f=s['Família'].fillna('Outras teses')).groupby('f').agg(processos=('Pasta','size'),recentes=('ano',lambda x:int((x>=2022).sum())),ativos=('Status',lambda x:int((x=='Ativo').sum()))).reset_index().sort_values('processos',ascending=False)
print(st.to_string())
# headline numbers
print(dict(proc=len(p),cli=p['Cliente principal'].nunique(),sul=int(p.sul.sum()),sulcli=s['Cliente principal'].nunique(),semuf=int(p.UF2.isna().sum()), rec_nac=int((p.ano>=2022).sum()), rec_sul=int((s.ano>=2022).sum())))

# ---- prioridade final e arquivos do painel ----
def tier2(r):
  if r.familia.startswith('Habilitação'): return '0 · Etapa pós-êxito (não é tese de venda)'
  if r.p2022==0 or ((r.ano_mediano or 0)<2012 and r.p2025<10): return '5 · Não priorizar (tese madura)'
  if r.p2022>=20 and r.p2025<0.1*r.p2022: return '4 · Em queda — validar antes'
  if r.natureza in('Estadual','Municipal'): return '3 · Validar legislação local'
  if r.natureza.startswith('Federal') and r.p2025>=7 and r.ufs>=8: return '1 · Levar já ao Sul'
  return '2 · Testar no Sul'
t['prioridade']=t.apply(tier2,axis=1)
t=t.sort_values(['prioridade','p2025','p2022'],ascending=[True,False,False])
code=open(__file__).read()
def dump(name,df,desc):
  json.dump({'rows':json.loads(df.to_json(orient='records',force_ascii=False)),'meta':[{'label':'an4.py','value':code,'type':'code','lang':'python'},{'label':'Input','value':'Processos PJ por tese.xlsx (aba Base PJ completa); estado de origem estimado por origem.py'},{'label':'origem.py','value':open('origem.py').read(),'type':'code','lang':'python'},{'label':'Conteúdo','value':desc}]},open(f'dash/{name}.json','w'),ensure_ascii=False)
import os; os.makedirs('dash',exist_ok=True)
dump('teses',t,'Uma linha por família de tese (processos originários, sem recursos/incidentes).')
dump('ufs',u,'Processos originários por UF do foro.')
dump('anos',tr,'Processos originários distribuídos por ano, Sul vs demais UFs.')
dump('sul_seg',sg,'Processos originários no Sul por segmento do cliente (estimado pelo nome).')
kp=pd.DataFrame([dict(processos=len(p),clientes=int(p['Cliente principal'].nunique()),sul_processos=int(p.sul.sum()),sul_clientes=int(s['Cliente principal'].nunique()),sem_uf=int(p.UF2.isna().sum()),df_foro=int(p['UF foro'].isin(['DF','BR']).sum()),df_ident=int((p['UF foro'].isin(['DF','BR'])&p.UF2.notna()).sum()),rec_nac=int((p.ano>=2022).sum()),rec_sul=int((s.ano>=2022).sum()),rec25_nac=int((p.ano>=2025).sum()),rec25_sul=int((s.ano>=2025).sum()))])
dump('kpis',kp,'Totais de processos originários.')
dump('origem_df',origin,'Processos ajuizados no DF ou em tribunal superior, por forma de identificação do estado de origem do cliente.')
print(t[['familia','prioridade','p2022','p2025']].to_string()); print(kp.T)
