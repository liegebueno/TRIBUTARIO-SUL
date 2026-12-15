import pandas as pd,json,runpy
g=runpy.run_path('opx.py')  # rebuilds workbook tables
r=g['r'];c=g['c'];a=g['a']
code=open('op.py').read()+'\n\n# ---- opx.py ----\n'+open('opx.py').read()+'\n\n# ---- opd.py ----\n'+open(__file__).read()
def dump(name,df,desc):
  df=df.copy()
  for k in df.columns:
    if str(df[k].dtype).startswith('datetime'): df[k]=df[k].dt.strftime('%Y-%m-%d')
  if 'ate_quando' in df: df['ate_quando']=df['ate_quando'].map(lambda v: v if isinstance(v,str) else pd.Timestamp(v).strftime('%Y-%m-%d'))
  json.dump({'rows':json.loads(df.to_json(orient='records',force_ascii=False)),'meta':[{'label':'op.py + opx.py','value':code,'type':'code','lang':'python'},{'label':'Input','value':'Relação - ações coletivas - trânsito em julgado.xlsx; Processos PJ por tese.xlsx'},{'label':'Conteúdo','value':desc}]},open(f'dash/{name}.json','w'),ensure_ascii=False)
cc=c[['Alcança clientes do Sul?','Matéria','Entidade coletiva','UF','Trânsito em julgado','Até quando','Empresa potencial']].copy()
cc['alcance']=cc['Alcança clientes do Sul?'].str.split(' –').str[0]
cc.columns=['alcance_detalhe','materia','entidade','uf','transito','ate_quando','empresa','alcance']
dump('coletivas',cc,'Ações coletivas transitadas em julgado e se alcançam clientes do Sul.')
rr=r.rename(columns={'Cliente':'cliente','UF':'uf','Segmento':'segmento','Coletiva transitada aproveitável':'coletiva','Oportunidades administrativas sugeridas':'adm','Teses já trabalhadas':'teses','Registros':'registros','Ativos':'ativos','Último ajuizamento':'ultimo'})
dump('clientes_sul',rr,'Clientes do Sul (estado de origem estimado) com coletiva aproveitável e matérias administrativas sugeridas.')
aa=a.rename(columns={'Matéria':'materia','Clientes do Sul no perfil':'clientes_sul','Segmentos do Sul que se encaixam':'segmentos','Empresa potencial':'empresa'})[['materia','clientes_sul','segmentos','empresa']]
dump('adm_sul',aa,'Teses administrativas e quantos clientes do Sul se encaixam no perfil (por segmento estimado).')
print(cc.alcance.value_counts(), len(rr), aa.head())
