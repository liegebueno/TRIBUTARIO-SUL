import pandas as pd,json
exec(open('cross2.py').read())
code=open('cross.py').read()+'\n\n# ---- cross2.py ----\n'+open('cross2.py').read()+'\n\n# ---- crossd.py ----\n'+open(__file__).read()
def dump(name,df,desc):
  json.dump({'rows':json.loads(df.to_json(orient='records',force_ascii=False)),'meta':[{'label':'cross.py + cross2.py','value':code,'type':'code','lang':'python'},{'label':'Input','value':'Processos PJ por tese.xlsx; estado de origem estimado (origem.py)'},{'label':'Conteúdo','value':desc}]},open(f'dash/{name}.json','w'),ensure_ascii=False)
import runpy as _r; _A=_r.run_path('aplica.py',run_name='lib')['A']
x['aplica']=x.familia.map(_A); nv['aplica']=nv.familia.map(_A)
dump('cross_fam',x,'Por tese: clientes ativos da carteira com perfil para a tese que ainda não a têm.')
dump('novos',nv,'Teses de prioridade 1 e 2 com ritmo de ajuizamento anual (2022–24 vs 2025–26) e segmentos-alvo.')
top=act[act.n_op>0].sort_values(['ativos','n_op'],ascending=False).head(300)
top=top.rename(columns={'Cliente principal':'cliente'})[['cliente','uf','segmento','ativos','n_op','oportunidades','teses_atuais']]
top['ult']=None
top=top.drop(columns='ult')
dump('cross_cli',top,'Os 300 clientes ativos com mais processos ativos e com ao menos uma tese a oferecer.')
# full xlsx
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
wb=Workbook();F='Arial';H=Font(name=F,bold=True,color='FFFFFF');HF=PatternFill('solid',fgColor='1F3864');B=Font(name=F,size=10)
def sheet(ws,df,w):
  for j,c in enumerate(df.columns,1):
    k=ws.cell(1,j,c);k.font=H;k.fill=HF;k.alignment=Alignment(wrap_text=True,vertical='center');ws.column_dimensions[get_column_letter(j)].width=w[j-1]
  for i,row in enumerate(df.itertuples(index=False),2):
    for j,v in enumerate(row,1):
      if isinstance(v,float) and pd.isna(v): v=None
      c=ws.cell(i,j,v);c.font=B;c.alignment=Alignment(wrap_text=True,vertical='top')
  ws.freeze_panes='A2';ws.auto_filter.ref=f'A1:{get_column_letter(len(df.columns))}{ws.max_row}'
full=act[act.n_op>0].sort_values(['ativos','n_op'],ascending=False).rename(columns={'Cliente principal':'Cliente','uf':'UF de origem (estimada)','segmento':'Segmento (estimado)','ativos':'Processos ativos','n_op':'Nº de teses a oferecer','oportunidades':'Teses a oferecer','teses_atuais':'Teses já trabalhadas'})
cols=['Cliente','UF de origem (estimada)','Segmento (estimado)','Processos ativos','Nº de teses a oferecer','Teses a oferecer','Teses já trabalhadas']
sheet(wb.active,full[cols],[48,10,20,10,10,80,80]); wb.active.title='Clientes x teses a oferecer'
sheet(wb.create_sheet('Por tese'),x.rename(columns={'familia':'Tese','prioridade':'Prioridade','segmentos_alvo':'Segmentos-alvo','clientes_com_tese':'Clientes que já têm','potenciais':'Clientes ativos a oferecer','potenciais_sindicatos':'…dos quais sindicatos/associações (via coletiva)','potenciais_sul':'…dos quais no Sul','top_ufs':'Principais UFs','top_segmentos':'Principais segmentos','aplica':'A quem se aplica'}),[44,20,60,12,12,14,12,30,50,60])
sheet(wb.create_sheet('Teses p novos clientes'),nv.rename(columns={'familia':'Tese','prioridade':'Prioridade','natureza':'Natureza','p2025':'Processos 2025–26','ano_2022_24':'Média/ano 2022–24','ano_2025_26':'Média/ano 2025–26','crescimento':'Ritmo 2025–26 ÷ 2022–24','clientes':'Clientes que já têm','ufs':'UFs','segmentos':'Segmentos que mais usam','segmentos_alvo':'Segmentos-alvo','top_ufs':'Principais UFs','aplica':'A quem se aplica'}),[44,20,14,10,10,10,10,10,6,40,60,30,60])
ws0=wb.create_sheet('Ressalva',0); ws0['A1']='Ressalva: a base de processos não traz o regime tributário dos clientes (lucro real, presumido ou Simples), que define se cada tese se aplica. Os segmentos e as teses sugeridas são indicações: confirme o regime e o enquadramento de cada empresa antes da abordagem.'; ws0['A1'].font=Font(name=F,size=11,bold=True); ws0['A1'].alignment=Alignment(wrap_text=True); ws0.column_dimensions['A'].width=120; ws0.row_dimensions[1].height=60
wb.save('out/Venda cruzada e teses para novos clientes.xlsx')
print(len(full))
