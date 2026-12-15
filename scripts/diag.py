# Diagnóstico tributário de SINDIPAR (hospitais PR) e SINCAPR (atacadistas PR): pares na carteira, teses e oportunidades.
import pandas as pd,re,json,unicodedata,runpy
def n(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().upper()).strip()
b=pd.read_pickle('base3.pkl'); b['_n']=b['Cliente principal'].map(n)
src=open('an5.py').read(); exec(src[src.index('FAM=['):src.index("b['Família']")])
b['Família']=b['Tese'].map(fam)
A=dict(runpy.run_path('aplica.py',run_name='lib')['A'])
_ad=pd.read_excel('in3/col.xlsx',sheet_name='ADMINISTRATIVAS',header=1).iloc[:,1:].dropna(how='all')
for _m,_e in zip(_ad.iloc[:,0],_ad.iloc[:,2]): A.setdefault(str(_m),str(_e).strip())
A.setdefault('Consultoria em reforma tributária','Empresas do lucro real e presumido.')
t=pd.DataFrame(json.load(open('dash/teses.json'))['rows']).set_index('familia')
p=b[b.Tipo=='Processo']
PEERS={'SINDIPAR':r'SIND.*(HOSPITA|SERVICOS DE SAUDE)|SINDHOSP|SINDHES|SINDESS',
       'SINCAPR':r'(SIND|ASSOC|UNIAO).*(ATACAD|DISTRIBUIDOR)'}
EXCL={'SINCAPR':r'TURISMO|CONCESSIONARIOS|VEICULOS|FORD|CHERY|AUDI'}
pares=[];peer_fams={}
for k,pat in PEERS.items():
  m=p[p._n.str.contains(pat)]
  if k in EXCL: m=m[~m._n.str.contains(EXCL[k])]
  if k=='SINDIPAR': m=m[~m._n.str.contains('TURISMO')]
  for c,g in m.groupby('Cliente principal'):
    rec=g[g.ano>=2018]
    pares.append(dict(alvo=k,entidade=c,uf=g['UF origem'].dropna().iloc[0] if g['UF origem'].notna().any() else '',
      processos=len(g),ativos=int((g.Status=='Ativo').sum()),ultimo=int(g.ano.max()) if g.ano.notna().any() else None,
      teses_recentes='; '.join(sorted(set(rec['Família'].dropna()))) or '—'))
  peer_fams[k]=m.groupby('Família')['Cliente principal'].nunique()
  PAYF=['INSS – Verbas indenizatórias','INSS – Horas extras e terço de férias','RAT – Verbas sem risco','INSS – Reclamação trabalhista']
  peer_fams[k]['Pacote folha (INSS verbas, horas extras/terço, RAT, reclamação)']=m[m['Família'].isin(PAYF)]['Cliente principal'].nunique()
pares=pd.DataFrame(pares).sort_values(['alvo','ultimo'],ascending=[True,False])
# carteira PR do segmento
cs=pd.DataFrame(json.load(open('dash/clientes_sul.json'))['rows'])
pr_saude=cs[(cs.uf=='PR')&(cs.segmento=='Saúde')]; pr_com=cs[(cs.uf=='PR')&(cs.segmento.isin(['Comércio/varejo','Bebidas','Combustíveis']))]
# oportunidades
J,AD,L='Judicial – MS coletivo','Administrativa (associados)','Validar legislação local'
OP={'SINDIPAR':[
 ('PIS/COFINS – Exclusão do ISS',J,'Hospitais e clínicas do lucro real ou presumido pagam ISS sobre a receita: tese central do setor.'),
 ('IRPJ/CSLL – Adicional 10% Lucro Presumido (LC 224/25)',J,'Clínicas, laboratórios e hospitais do lucro presumido; tese nova, em alta.'),
 ('IRPJ/CSLL – Exclusão ICMS/ISS (Lei 12.973)',J,'Exclusão do ISS da base presumida de IRPJ/CSLL para associados do presumido.'),
 ('PIS/COFINS – Alargamento da base (Lei 12.973)',J,'Receitas fora da prestação de serviço (aluguéis de espaço, estacionamento, financeiras).'),
 ('Pacote folha (INSS verbas, horas extras/terço, RAT, reclamação)',J,'Setor intensivo em mão de obra (enfermagem 24h, plantões, horas extras).'),
 ('Reajuste Tabela SUS',J,'Para associados que atendem pelo SUS (filantrópicos e conveniados). Hoje é a tese de saúde que mais trazemos.'),
 ('Equiparação hospitalar',AD,'Clínicas do presumido com exames e procedimentos: presunção de 8%/12% no IRPJ/CSLL.'),
 ('Verbas indenizatórias',AD,'Revisão administrativa da folha e compensação.'),
 ('Reenquadramento da alíquota do RAT/SAT',AD,'Atividade preponderante pode ter grau de risco menor que o do CNAE principal.'),
 ('ICMS – Seletividade (energia/telecom/combustíveis)',L,'Hospitais têm conta de energia alta; depende da legislação do PR e da modulação.'),
 ('Consultoria em reforma tributária',AD,'Serviços de saúde têm alíquota reduzida de CBS/IBS na reforma: planejamento da transição e dos contratos com operadoras e SUS.')],
'SINCAPR':[
 ('PIS/COFINS – Exclusão do ICMS',J,'Atacadistas do lucro real ou presumido: a tese mais ajuizada pelo escritório em 2025–26.'),
 ('PIS/COFINS – Exclusão do ICMS-ST',J,'Distribuidores substituídos que compram com ICMS-ST (alimentos, bebidas, higiene, autopeças).'),
 ('PIS/COFINS – Custo de aquisição (ICMS/IPI)',J,'Lucro real: crédito de PIS/Cofins sobre compras sem excluir o ICMS.'),
 ('PIS/COFINS – Insumos',J,'Lucro real: frete, armazenagem, logística e embalagens como insumo do distribuidor.'),
 ('PIS/COFINS – Descontos varejistas',J,'Bonificações e descontos recebidos da indústria fora da base do PIS/Cofins.'),
 ('IRPJ/CSLL – Exclusão ICMS/ISS (Lei 12.973)',J,'Associados do lucro presumido: ICMS fora da receita bruta do IRPJ/CSLL.'),
 ('Incentivos fiscais (IRPJ/CSLL/PIS/COFINS)',J,'Benefícios de ICMS do PR (crédito presumido, redução de base) fora do IRPJ/CSLL. Em queda: validar antes.'),
 ('Pacote folha (INSS verbas, horas extras/terço, RAT, reclamação)',J,'Centros de distribuição com folha grande e turnos.'),
 ('Exclusão do ICMS Difal da base de cálculo do PIS e da Cofins',AD,'Vendas interestaduais a consumidor final.'),
 ('Ressarcimento de ICMS ST',L,'Venda por preço abaixo do presumido ou para fora do estado; regras do PR.'),
 ('Créditos de ICMS sobre produtos intermediários',L,'Embalagens e materiais de consumo nos CDs; regras do PR.'),
 ('Consultoria em reforma tributária',AD,'Fim gradual do ICMS (e da substituição tributária) até 2033 e crédito amplo de CBS/IBS: impacto direto em preço e margem do distribuidor.')]}
rows=[]
for k,lst in OP.items():
  for tese,via,obs in lst:
    tr=t.loc[tese] if tese in t.index else None
    if tese.startswith('Pacote folha'): tr=t.loc[PAYF].sum(numeric_only=True)
    rows.append(dict(alvo=k,tese=tese,via=via,observacao=obs,aplica=A.get(tese,''),
      p2025=int(tr.p2025) if tr is not None else None, clientes=int(tr.clientes) if tr is not None else None,
      pares_com_tese=int(peer_fams[k].get(tese,0)) if tese in peer_fams[k].index else 0))
op=pd.DataFrame(rows)
res=pd.DataFrame([
 dict(alvo='SINDIPAR',nome='SINDIPAR – Sindicato dos Hospitais e Estabelecimentos de Serviços de Saúde do Paraná',pares=int((pares.alvo=='SINDIPAR').sum()),pares_ativos=int(((pares.alvo=='SINDIPAR')&(pares.ativos>0)).sum()),clientes_pr_segmento=len(pr_saude)),
 dict(alvo='SINCAPR',nome='SINCAPR – Sindicato do Comércio Atacadista e Distribuidores do Estado do Paraná',pares=int((pares.alvo=='SINCAPR').sum()),pares_ativos=int(((pares.alvo=='SINCAPR')&(pares.ativos>0)).sum()),clientes_pr_segmento=len(pr_com))])
print(res.to_string()); print(pares[['alvo','entidade','uf','ultimo','ativos']].to_string()); print(op[['alvo','tese','p2025','pares_com_tese']].to_string())
code=open(__file__).read()
def dump(name,df,desc):
  json.dump({'rows':json.loads(df.to_json(orient='records',force_ascii=False)),'meta':[{'label':'diag.py','value':code,'type':'code','lang':'python'},{'label':'Input','value':'Processos PJ por tese.xlsx; Relação de coletivas e administrativas'},{'label':'Conteúdo','value':desc}]},open(f'dash/{name}.json','w'),ensure_ascii=False)
dump('diag_resumo',res,'Resumo do diagnóstico de cada sindicato.')
dump('diag_pares',pares,'Sindicatos e associações do mesmo setor já atendidos pelo escritório, com as teses desde 2018.')
dump('diag_op',op,'Teses e serviços recomendados para cada sindicato, com via, tração nacional e quantos pares já têm a tese.')
