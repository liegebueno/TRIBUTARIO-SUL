import pandas as pd,re,unicodedata
def n(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().upper()).strip()
b=pd.read_pickle('base3.pkl')
exec(open('an5.py').read().split("def fam(t):")[0].split("FAM=[",1)[0])  # imports only
src=open('an5.py').read(); fam_block=src[src.index('FAM=['):src.index("b['Família']")]
exec(fam_block)
b['Família']=b['Tese'].map(fam)
SUL={'PR','SC','RS'}
s=b[b['UF origem'].isin(SUL)]
SEG2=[('Combustíveis',r'POSTO|COMBUST|PETROL|DIESEL|LUBRIF|\bTRR\b|DERIVADOS|SINDIPETRO|SULPETRO'),('Saúde',r'HOSPITAL|CLINICA|SAUDE|MATERNIDADE|SANTA CASA|LABORAT|DIAGNOST|MEDIC|APAE|EXCEPCIONAIS|PAIS E AMIGOS|EXCEP\b|SANATORIO|POLICLINICA|TERAPIA|IRMANDADE|CARDIO|ONCO|ORTOP|ODONTO|NEFRO|RADIOL|IMAGEM|PESTALOZZI|BENEFICENTE|CARIDADE'),
('Sindicatos/associações',r'^SIND|SINDICATO|ASSOCIACAO|FEDERACAO|\bCDL\b|CAMARA D'),('Agro/agroindústria',r'AGRO|AGRICOLA|PECUARIA|FRIGORIF|LATICINI|AVICOLA|CEREAL|GRAOS|SEMENTE|USINA|ACUCAR|ARROZ|FUMO|TABACO|COOPERATIVA'),
('Construção',r'CONSTRU|ENGENHARIA|INCORPORA|EMPREEND|EDIFIC|ELEVADOR'),('Veículos',r'VEICULOS|AUTOMOV|MOTORS|CONCESSION|AUTO PECAS|\bVW\b|FORD|CHEVROLET|FIAT|TOYOTA|HONDA|HYUNDAI|RENAULT|NISSAN|CHERY'),
('Bebidas',r'BEBIDA|CERVEJ|REFRIG|AGUAS MINERAIS|DESTILARIA|VINICOLA|VINHO'),('Transporte',r'TRANSPORT|VIACAO|LOGISTIC|CARGAS|EXPRESSO|ONIBUS'),('Rádio/TV',r'RADIO|TELEVIS|\bTV\b|COMUNICAC|JORNAL|EMISSORA'),
('Partidos',r'PARTIDO|DIRETORIO|ELEICAO'),('Comércio/varejo',r'SUPERMERC|MERCADO|ATACAD|MAGAZINE|LOJA|COMERCIO|COMERCIAL|FARMACIA|DROGARIA|CALCADOS|MOVEIS|DISTRIBUIDORA'),
('Indústria',r'INDUSTRIA|INDUSTRIAL|METALURG|TEXTIL|ALIMENTOS|BORRACHA|PLASTIC|QUIMIC|MADEIR|PAPEL|EMBALAG|MALHAS|CONFEC|FUNDICAO|IND\b'),('Serviços',r'SERVICOS|HOTEL|EDUCAC|ESCOLA|ENSINO|MAO DE OBRA|TECNOLOGIA|CONSULTORIA')]
def seg(c):
  c=n(c)
  for k,r in SEG2:
    if re.search(r,c): return k
  return 'Não identificado'
ADM={'Combustíveis':['Evaporação de combustível','PIS e Cofins ST (restituição)','Ressarcimento de ICMS ST','Exclusão do ICMS ST da base do PIS/Cofins','Verbas indenizatórias'],
'Saúde':['Equiparação hospitalar (presumido)','Verbas indenizatórias','Reenquadramento RAT/SAT'],
'Indústria':['Créditos da não cumulatividade de PIS/Cofins','Subvenções para investimento','Créditos de ICMS sobre produtos intermediários','Reenquadramento RAT/SAT','JCP','Verbas indenizatórias'],
'Agro/agroindústria':['Créditos presumidos da agroindústria','Salário-educação de produtor rural','Créditos da não cumulatividade de PIS/Cofins','Subvenções para investimento'],
'Construção':['Redução de presunção (empreitada global)','Verbas indenizatórias','Reenquadramento RAT/SAT'],
'Veículos':['Exclusão do ICMS ST da base do PIS/Cofins','PIS e Cofins ST (restituição)','Exclusão do ICMS Difal da base do PIS/Cofins','Verbas indenizatórias'],
'Comércio/varejo':['Exclusão do ICMS ST da base do PIS/Cofins','Exclusão do ICMS Difal da base do PIS/Cofins','PIS e Cofins ST (restituição)','Verbas indenizatórias'],
'Bebidas':['Exclusão do ICMS ST da base do PIS/Cofins','Créditos da não cumulatividade de PIS/Cofins','Ressarcimento de ICMS ST'],
'Transporte':['Créditos da não cumulatividade de PIS/Cofins','Verbas indenizatórias','Reenquadramento RAT/SAT'],
'Serviços':['Verbas indenizatórias','Reenquadramento RAT/SAT'],
'Sindicatos/associações':['Novo MS coletivo para a categoria (teses prioridade 1)'],
'Rádio/TV':['Verbas indenizatórias','Reenquadramento RAT/SAT'],'Partidos':[],'Não identificado':['Verbas indenizatórias','Exclusão do ICMS ST/Difal (se comércio)']}
rows=[]
for c,g in s.groupby('Cliente principal'):
  sg=seg(c); ufo=g['UF origem'].value_counts().index[0]
  fams=sorted(set(g['Família'].dropna()))
  hasICMS=any('Exclusão do ICMS' in f for f in fams)
  col=[]
  if ufo=='RS' and sg=='Combustíveis' and not re.search('SIND',n(c)):
    col.append('Sulpetro – Exclusão do ICMS (prazo 27/07/2028)'+(' · já tem ação própria' if hasICMS else ''))
  if sg=='Veículos': col.append('ABRADIF/Assochery – SELIC IRPJ/CSLL (se for concessionária Ford/Chery associada)')
  adm=[a for a in ADM.get(sg,[]) if not (a.startswith('Verbas') and any('Verbas indeniz' in f for f in fams))]
  ativos=int((g.Status=='Ativo').sum()); ult=g['ano'].max()
  rows.append(dict(Cliente=c,UF=ufo,Segmento=sg,Registros=len(g),Ativos=ativos,**{'Último ajuizamento':int(ult) if pd.notna(ult) else None},
    **{'Teses já trabalhadas':'; '.join(fams) or '; '.join(g.Tese.value_counts().index[:3])},
    **{'Coletiva transitada aproveitável':'; '.join(col)},**{'Oportunidades administrativas sugeridas':'; '.join(adm)}))
r=pd.DataFrame(rows).sort_values(['Coletiva transitada aproveitável','UF','Segmento','Ativos'],ascending=[False,True,True,False])
print(len(r)); print(r.Segmento.value_counts().to_string()); print(r.UF.value_counts())
print(r[r['Coletiva transitada aproveitável']!=''][['Cliente','UF','Segmento','Coletiva transitada aproveitável']].to_string())
print(r[r.Segmento=='Sindicatos/associações'][['Cliente','UF','Teses já trabalhadas']].to_string())
r.to_pickle('op.pkl')
# postos RS em toda a base (qualquer tese), e clientes RS combustíveis
