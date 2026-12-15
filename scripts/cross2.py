import pandas as pd,re,json,runpy
cl=pd.read_pickle('cross.pkl')
t=pd.DataFrame(json.load(open('dash/teses.json'))['rows']).set_index('familia')
S='Sindicatos/associações'
COM,IND,BEB,VEI,COMB,SAU,CONS,SERV,TRA,AGR,NI='Comércio/varejo','Indústria','Bebidas','Veículos','Combustíveis','Saúde','Construção','Serviços','Transporte','Agro/agroindústria','Não identificado'
FIT={'PIS/COFINS – Exclusão do ICMS':[COM,IND,BEB,VEI,AGR,S],
'PIS/COFINS – Exclusão do ICMS-ST':[COM,VEI,BEB,COMB,S],
'PIS/COFINS – Exclusão do ISS':[SAU,CONS,SERV,TRA,S],
'PIS/COFINS – Alargamento da base (Lei 12.973)':[COM,IND,SAU,SERV,CONS,TRA,BEB,VEI,S],
'IRPJ/CSLL – Lei 12.973':[COM,IND,SAU,SERV,CONS,TRA,BEB,VEI,S],
'PIS/COFINS – Custo de aquisição (ICMS/IPI)':[COM,IND,VEI,COMB,BEB,S],
'PIS/COFINS – Descontos varejistas':[COM,COMB,S],
'PIS/COFINS – Insumos':[IND,TRA,AGR,BEB,CONS,S],
'IRPJ/CSLL – Adicional 10% Lucro Presumido (LC 224/25)':[SAU,SERV,CONS,COM,COMB,TRA,S],
'PIS/COFINS – ST veículos':[VEI],
'PIS/COFINS – LC 192/2022 (combustíveis)':[COMB],
'Reajuste Tabela SUS':[SAU]}
PAY=['INSS – Verbas indenizatórias','INSS – Horas extras e terço de férias','RAT – Verbas sem risco','INSS – Reclamação trabalhista']
PKG='Pacote folha (INSS verbas, horas extras/terço, RAT, reclamação)'
act=cl[cl.ativo].copy()
rows=[];per={}
for f,segs in FIT.items():
  has=cl.fams.map(lambda s:f in s)
  pot=act[act.segmento.isin(segs)&~act.fams.map(lambda s:f in s)]
  for c in pot['Cliente principal']: per.setdefault(c,[]).append(f)
  rows.append((f,segs,int(has.sum()),pot))
payhas=cl.fams.map(lambda s:any(x in s for x in PAY))
potp=act[~act.segmento.isin(['Partidos'])&~act.fams.map(lambda s:all(x in s for x in PAY))]
for c in potp['Cliente principal']: per.setdefault(c,[]).append(PKG)
rows.append((PKG,['Todos com folha'],int(payhas.sum()),potp))
out=[]
for f,segs,nh,pot in rows:
  tr=t.loc[f] if f in t.index else None
  out.append(dict(familia=f,prioridade=(tr.prioridade if tr is not None else '1 · Levar já ao Sul'),segmentos_alvo=', '.join(segs),clientes_com_tese=nh,
    potenciais=len(pot),potenciais_sindicatos=int((pot.segmento==S).sum()),potenciais_sul=int(pot.uf.isin(['PR','SC','RS']).sum()),
    top_ufs=', '.join(f'{k} ({v})' for k,v in pot.uf.value_counts().head(3).items()),
    top_segmentos=', '.join(f'{k} ({v})' for k,v in pot.segmento.value_counts().head(3).items())))
x=pd.DataFrame(out).sort_values('potenciais',ascending=False)
act['oportunidades']=act['Cliente principal'].map(lambda c:'; '.join(per.get(c,[])))
act['n_op']=act['Cliente principal'].map(lambda c:len(per.get(c,[])))
act['teses_atuais']=act.fams.map(lambda s:'; '.join(sorted(s)))
# novos clientes
nv=t[t.prioridade.str[0].isin(['1','2'])&~t.index.str.startswith('Eleitoral')].copy()
nv['ano_2022_24']=((nv.p2022-nv.p2025)/3).round(1); nv['ano_2025_26']=(nv.p2025/2).round(1)
nv['crescimento']=(nv.ano_2025_26/nv.ano_2022_24.replace(0,float('nan'))).round(2)
nv['segmentos_alvo']=[', '.join(FIT.get(f,['Todos com folha'])) for f in nv.index]
nv=nv.reset_index()[['familia','prioridade','natureza','p2025','ano_2022_24','ano_2025_26','crescimento','clientes','ufs','segmentos','segmentos_alvo','top_ufs']].sort_values('p2025',ascending=False)
pd.set_option('display.width',250)
print(x.to_string()); print(nv.to_string())
print(act.n_op.describe()); 
x.to_pickle('x_fam.pkl'); act.to_pickle('x_cli.pkl'); nv.to_pickle('x_novos.pkl')
