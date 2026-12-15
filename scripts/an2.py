import pandas as pd,re,unicodedata
b=pd.read_pickle('base.pkl')
def n(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().upper()).strip()
CAT=[('Eleitoral / radiodifusão',r'ELEITORAL'),('Saúde (SUS)',r'\bSUS\b'),
('Trabalhista',r'TRABALHIST|RECLAMA|VERBAS RESCIS|RESCISORIA'),
('Previdenciário / folha',r'INSS|SAT\b|RAT\b|PRO.?LABORE|SALARIO EDUCACAO|INCRA|TERCEIROS|AUXILIO|SALARIO MATERNIDADE|FGTS|FOLHA|PREVIDENC|SEBRAE|SESC|SENAI|SISTEMA S'),
('PIS/COFINS',r'PIS|COFINS|FINSOCIAL|PPE'),
('ICMS / estadual',r'ICMS|SINCOR|SEFAZ|ITCMD|IPVA'),
('IRPJ/CSLL',r'IRPJ|CSLL|LUCRO'),
('IPI / comércio exterior',r'IPI|SISCOMEX|IMPORTA|CIDE|ADUAN|MERCADORIA'),
('ISS / municipal',r'\bISS\b|IPTU|ITBI|TAXA DE|CIP\b|ILUMINACAO'),
('Defesa fiscal / cobrança',r'EXECUCAO FISCAL|AUTO DE INFRACAO|ANULATORIA|DEBITO|CND|PARCELAMENTO|PROTESTO|EMBARGOS|HABILITACAO DE CREDITO|DEFESA ADMIN|COMPENSACAO|SIMPLES|240 MESES'),
('Regulatório (ANP/energia)',r'ANP|TUST|TUSD|ENERGIA|APAGAO'),
('Cível / contratos',r'INDENIZ|CONTRAT|MONITORIA|EXECUCAO|CONSUMO|COBRANCA|DANO|OBRIGACAO'),]
def cat(t):
  t=n(t)
  if t=='SEM TESE INFORMADA': return 'Sem tese'
  for c,r in CAT:
    if re.search(r,t): return c
  return 'Outros'
b['Categoria']=b['Tese'].map(cat)
SEG=[('Combustíveis',r'POSTO|COMBUST|PETROL|DIESEL|LUBRIF|TRR|DERIVADOS|GAS\b|DISTRIBUIDORA DE PETR'),('Bebidas',r'BEBIDA|CERVEJ|REFRIG|AGUAS MINERAIS|DESTILARIA'),
('Saúde',r'HOSPITAL|CLINICA|SAUDE|MATERNIDADE|SANTA CASA|LABORAT|DIAGNOST|MEDIC|APAE|EXCEPCIONAIS|PAIS E AMIGOS|EXCEP\b|SANATORIO|POLICLINICA|UTI|TERAPIA|IRMANDADE|CARDIO|ONCO|ORTOP|ODONTO'),
('Rádio/TV/comunicação',r'RADIO|TELEVIS|\bTV\b|COMUNICAC|RADIODIFUS|JORNAL|EMISSORA'),('Partidos políticos',r'PARTIDO|DIRETORIO'),
('Sindicatos/associações',r'SINDICATO|SIND|ASSOCIACAO|FEDERACAO|CONFEDERACAO|CDL|CAMARA D'),
('Transporte',r'TRANSPORT|VIACAO|LOGISTIC|CARGAS|EXPRESSO|ONIBUS'),('Supermercados/varejo',r'SUPERMERC|MERCADO|ATACAD|MAGAZINE|LOJAS|COMERCIO VAREJ|FARMACIA|DROGARIA|CALCADOS|MOVEIS'),
('Veículos',r'VEICULOS|AUTOMOV|MOTORS|CONCESSION|AUTO PECAS'),('Indústria',r'INDUSTRIA|INDUSTRIAL|METALURG|TEXTIL|ALIMENTOS|FRIGORIF|USINA|ACUCAR'),
('Educação',r'ESCOLA|COLEGIO|EDUCAC|ENSINO|FACULDADE|UNIVERSIDADE|CURSO')]
def seg(c):
  c=n(c)
  for s,r in SEG:
    if re.search(r,c): return s
  return 'Outros / não identificado'
b['Segmento']=b['Cliente principal'].map(seg)
SUL={'PR','SC','RS'}
REG={'Sul':SUL,'Sudeste':{'SP','RJ','MG','ES'},'Nordeste':{'PE','CE','BA','PB','MA','AL','PI','RN','SE'},'Norte':{'AC','PA','AM','RO','RR','AP','TO'},'Centro-Oeste':{'DF','GO','MT','MS'}}
b['Região']=b['UF2'].map(lambda u:next((k for k,v in REG.items() if u in v),'Não informada' if pd.isna(u) else 'Outros'))
b.to_pickle('base2.pkl')
p=b[b.Tipo=='Processo']
print(p.Categoria.value_counts().to_string()); print(p.Segmento.value_counts().to_string()); print(p.Região.value_counts().to_string())
print(p[p.Categoria=='Outros'].Tese.value_counts().head(40).to_string())
