import pandas as pd,re,unicodedata
def n(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().upper()).strip()
b=pd.read_pickle('base2.pkl')
UFS='AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split()
est=pd.read_csv('ext/estados.csv',encoding='utf-8-sig')
ST=[('RIO GRANDE DO NORTE','RN'),('RIO GRANDE DO SUL','RS'),('MATO GROSSO DO SUL','MS'),('MATO GROSSO','MT'),('ESPIRITO SANTO','ES'),('RIO DE JANEIRO','RJ'),('SAO PAULO','SP'),('MINAS GERAIS','MG'),('SANTA CATARINA','SC'),('DISTRITO FEDERAL','DF')]
ST+=[(n(r.nome),r.uf) for r in est.itertuples() if n(r.nome) not in [s for s,_ in ST]]
GENT=[('SUL.?MATO.?GROSSENSE','MS'),('MATO.?GROSSENSE','MT'),('RIO.?GRANDENSE DO NORTE|NORTE.?RIO.?GRANDENSE|POTIGUAR','RN'),('GAUCH|SUL.?RIO.?GRANDENSE|RIOGRANDENSE','RS'),('CATARINENSE','SC'),('PARANAENSE','PR'),('PAULISTA','SP'),('MINEIR','MG'),('BAIAN','BA'),('CEARENSE','CE'),('PERNAMBUCAN','PE'),('ALAGOAN','AL'),('SERGIPAN','SE'),('PARAIBAN','PB'),('PIAUIENSE','PI'),('MARANHENSE','MA'),('PARAENSE','PA'),('AMAZONENSE','AM'),('CAPIXABA','ES'),('FLUMINENSE|CARIOCA','RJ'),('GOIAN','GO'),('TOCANTINENSE','TO'),('ACREAN','AC'),('RONDONIENSE','RO'),('RORAIMENSE','RR'),('AMAPAENSE','AP')]
STATE_WORDS={s for s,_ in ST}
def uf_from_text(t, allow_df=False):
  t=n(t)
  if not t or t=='NAN': return None
  m=re.search(r'(?:[/\-\(]\s*|\bEM [A-Z ]+/)(%s)\b\)?\s*$'%'|'.join(UFS),t) or re.search(r'[/\-]\s?(%s)\b'%'|'.join(UFS),t)
  if m and (allow_df or m.group(1)!='DF'): return m.group(1)
  for s,u in ST:
    if re.search(r'\b(ESTADO D[OAE]S?|D[OAE]S?|EM|NO|NA|-)\s+'+s+r'\b',t) or t.endswith(' '+s):
      if s=='PARA' and not re.search(r'(ESTADO DO|DO) PARA\b',t): continue
      if u=='DF' and not allow_df: continue
      return u
  for r_,u in GENT:
    if re.search(r'\b('+r_+')',t): return u
  return None
# cidades
mu=pd.read_csv('ext/municipios.csv'); cod={r.codigo_uf:r.uf for r in est.itertuples()}
mu['n']=mu.nome.map(n); mu['uf']=mu.codigo_uf.map(cod)
cnt=mu.n.value_counts()
STOP={'CARIDADE','MISERICORDIA','BENEFICENTE','HOSPITALAR','EXCEPCIONAIS','SOCORRO','AMPARO','PIEDADE','REDENCAO','SALVACAO','CANAA','BETANIA','NAZARE','BELO','FORTUNA','COLORADO','PROGRESSO','PIONEIROS','UNIAO','ESPERANCA','CENTRAL','PLANALTO','PROGRESSO','PARAISO','BONITO','SERRANA','VITORIA','NATAL','SAUDE','BOA VISTA','AMERICA','PRIMAVERA','ALIANCA','TRIUNFO','INDEPENDENCIA','LIBERDADE','CONFIANCA','SOLEDADE','HARMONIA','CONCORDIA','IGUACU','JUSTINOPOLIS','VERA','CANDIDO','PALMAS','PORTO','PATOS','PRATA','BURITI','CRUZ','LUZ','PAZ','ALVORADA','NOVA','MATRIZ','FRONTEIRA','ARACI','ITAPEVA','SANTO','PIRES','SOUSA','SOUZA','FERREIRA','DOURADOS','PEROLA','ESTRELA','CORONEL','MARECHAL','GOVERNADOR','PRESIDENTE','DIAMANTE','RIBEIRAO','PASSOS','SERRA','BARRA','LAGOA','CAMPOS','PALMEIRA','PALMEIRAS','VARZEA','CAMPINAS','AGUA BOA','BOM JESUS','SANTA RITA','SANTA LUZIA','SAO JOSE','SAO JOAO','SANTA MARIA','SANTANA','SANTA CRUZ','SAO FRANCISCO','SAO PEDRO','SANTO ANTONIO','SAO DOMINGOS','SAO MIGUEL','SAO SEBASTIAO','SAO LUIS','RIO NEGRO','RIO BRANCO','MATO GROSSO','BELEM','CARIOCA','MONTE ALEGRE','FORMOSA','IPIRANGA','IGARAPE','CAMPO GRANDE','CURITIBANOS','ITAPIRANGA','JARDIM','ARAGUAIA','XINGU','MARINGA'}
uniq={k:mu[mu.n==k].uf.iloc[0] for k in cnt[cnt==1].index if len(k)>=5 and k not in STOP and k not in STATE_WORDS}
# capitais e cidades grandes ambíguas resolvidas pela maior
for k,u in [('BELO HORIZONTE','MG'),('PORTO ALEGRE','RS'),('CURITIBA','PR'),('FLORIANOPOLIS','SC'),('SALVADOR','BA'),('RECIFE','PE'),('FORTALEZA','CE'),('MANAUS','AM'),('BELEM','PA'),('GOIANIA','GO'),('CAMPO GRANDE','MS'),('CUIABA','MT'),('TERESINA','PI'),('SAO LUIS','MA'),('MACEIO','AL'),('ARACAJU','SE'),('JOAO PESSOA','PB'),('NATAL','RN'),('VITORIA','ES'),('PORTO VELHO','RO'),('RIO BRANCO','AC'),('MACAPA','AP'),('BOA VISTA','RR'),('PALMAS','TO'),('MARINGA','PR'),('JUIZ DE FORA','MG'),('UBERLANDIA','MG'),('CAMPINAS','SP'),('FEIRA DE SANTANA','BA'),('CAXIAS DO SUL','RS'),('JOINVILLE','SC'),('BLUMENAU','SC'),('LONDRINA','PR'),('PELOTAS','RS')]: uniq[k]=u
cities=sorted(uniq,key=len,reverse=True)
CRE=re.compile(r'\b(?:DE|DO|DA|EM|-)\s+('+'|'.join(map(re.escape,cities))+r')\b')
def uf_city(t):
  ms=list(CRE.finditer(n(t))); return uniq[ms[-1].group(1)] if ms else None
def uf_contra(t):
  tt=n(t)
  if re.search(r'BRASILIA|DISTRITO FEDERAL',tt): return None
  return uf_from_text(tt) or uf_city(tt)
# mode of other UFs per client (all records, foro not DF/BR)
oth=b[b.UF2.notna()&~b.UF2.isin(['DF','BR'])].groupby('Cliente principal').UF2.agg(lambda x:x.value_counts().index[0])
cache={}
def origem(r):
  if pd.notna(r.UF2) and r.UF2 not in('DF','BR'): return r.UF2,'Foro no próprio estado'
  c=r['Cliente principal']
  if c not in cache:
    u=uf_from_text(c,allow_df=True)
    cache[c]=(u,'Estado citado no nome do cliente') if u else None
  if cache[c]: return cache[c]
  u=uf_contra(r['Contrário principal'])
  if u: return u,'Autoridade/parte contrária local'
  if c in oth.index: return oth[c],'Outros processos do cliente'
  u=uf_city(c)
  if u: return u,'Cidade citada no nome do cliente'
  if pd.notna(r.UF2): return None,'Não identificada (ajuizado no DF/tribunal superior)'
  return None,'Não identificada (sem UF)'
o=b.apply(origem,axis=1,result_type='expand'); b['UF origem']=o[0]; b['Base da origem']=o[1]
b.to_pickle('base3.pkl')
p=b[b.Tipo=='Processo']
print(p['Base da origem'].value_counts().to_string())
d=p[p.UF2.isin(['DF','BR'])]
print('DF/BR',len(d)); print(d['Base da origem'].value_counts().to_string()); print(d['UF origem'].value_counts().head(27).to_string())
pd.set_option('display.width',250);pd.set_option('display.max_colwidth',70)
print(d[d['Base da origem'].str.startswith('Cidade')][['Cliente principal','UF origem']].drop_duplicates().head(40).to_string())
print(d[d['Base da origem'].str.startswith('Estado citado')][['Cliente principal','UF origem']].drop_duplicates().head(25).to_string())
