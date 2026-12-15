import pandas as pd,re,json,runpy
g=runpy.run_path('op.py'); seg=g['seg']; n=g['n']
b=pd.read_pickle('base3.pkl')
src=open('an5.py').read(); exec(src[src.index('FAM=['):src.index("b['Família']")])
b['Família']=b['Tese'].map(fam)
t=pd.DataFrame(json.load(open('dash/teses.json'))['rows'])
tier={r.familia:r.prioridade for r in t.itertuples()}
p=b[b.Tipo=='Processo'].copy()
cl=p.groupby('Cliente principal').agg(uf=('UF origem',lambda x:x.dropna().value_counts().index[0] if x.notna().any() else None),
  ativos=('Status',lambda x:int((x=='Ativo').sum())),ult=('ano','max'),n=('Pasta','size'),
  fams=('Família',lambda x:set(x.dropna()))).reset_index()
cl['segmento']=cl['Cliente principal'].map(seg)
cl['ativo']=(cl.ativos>0)|(cl.ult>=2020)
print(len(cl),cl.ativo.sum()); print(cl[cl.ativo].segmento.value_counts().to_string())
# fit: segments representing >=5% of the family's clients (excluding Não identificado), or payroll theses -> all
PAY={'INSS – Verbas indenizatórias','INSS – Horas extras e terço de férias','RAT – Verbas sem risco','INSS – Reclamação trabalhista'}
targets=[f for f,tr in tier.items() if tr[0] in '12' and f in set(p['Família'].dropna())]
rows=[];per_client={}
for f in targets:
  has=cl[cl.fams.map(lambda s:f in s)]
  sv=has.segmento.value_counts(); sv=sv[sv.index!='Não identificado']
  fit=set(sv[sv>=max(2,0.05*len(has))].index)
  if f in PAY: fit=set(cl.segmento.unique())-{'Partidos'}
  if f.startswith('Eleitoral'): fit={'Partidos'}
  if f=='Reajuste Tabela SUS': fit={'Saúde'}
  pot=cl[cl.ativo & cl.segmento.isin(fit) & ~cl.fams.map(lambda s:f in s)]
  for c in pot['Cliente principal']: per_client.setdefault(c,[]).append(f)
  rows.append(dict(familia=f,prioridade=tier[f],clientes_com_tese=len(has),potenciais=len(pot),
    potenciais_sul=int(pot.uf.isin(['PR','SC','RS']).sum()),
    segmentos_alvo=', '.join(sorted(fit)) if f not in PAY else 'Todos (empresas com folha)',
    top_segmentos_potenciais=', '.join(f'{k} ({v})' for k,v in pot.segmento.value_counts().head(3).items()),
    top_ufs_potenciais=', '.join(f'{k} ({v})' for k,v in pot.uf.value_counts().head(3).items())))
x=pd.DataFrame(rows).sort_values('potenciais',ascending=False)
pd.set_option('display.width',250);pd.set_option('display.max_colwidth',60)
print(x.to_string())
cl['oportunidades']=cl['Cliente principal'].map(lambda c:'; '.join(per_client.get(c,[])))
cl['n_op']=cl['Cliente principal'].map(lambda c:len(per_client.get(c,[])))
cl['teses_atuais']=cl.fams.map(lambda s:'; '.join(sorted(s)))
cl.to_pickle('cross.pkl'); x.to_pickle('cross_fam.pkl')
print(cl[cl.ativo].n_op.describe()); print((cl.n_op>0).sum())
