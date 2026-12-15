# Quem pode aproveitar cada família de tese. Texto de orientação comercial, a confirmar pela equipe técnica caso a caso.
import json
FOLHA='Empresas com empregados no lucro real ou presumido (no Simples, só as do Anexo IV, que recolhem a contribuição patronal).'
A={
'Habilitação de crédito (pós-trânsito)':'Clientes que já ganharam a ação e precisam habilitar o crédito na Receita para compensar. Etapa pós-êxito, não é tese de venda.',
'PIS/COFINS – Exclusão do ICMS':'Empresas do lucro real ou presumido que pagam ICMS próprio nas vendas (comércio, indústria, distribuição). Não se aplica ao Simples.',
'PIS/COFINS – Exclusão do ICMS-ST':'Empresas do lucro real ou presumido que compram mercadorias com ICMS-ST (contribuinte substituído), como varejo, autopeças, bebidas e materiais de construção.',
'PIS/COFINS – Exclusão do ISS':'Prestadoras de serviço do lucro real ou presumido que pagam ISS (saúde, construção, engenharia, educação, tecnologia). Não se aplica ao Simples.',
'PIS/COFINS – Insumos':'Empresas do lucro real (PIS/Cofins não cumulativo) com custos essenciais à atividade, sobretudo indústria, transporte e agroindústria.',
'PIS/COFINS – LC 192/2022 (combustíveis)':'Postos, TRRs e distribuidoras de combustíveis que revenderam diesel, GLP e afins em 2022. Confirmar o regime de apuração.',
'PIS/COFINS – ST veículos':'Concessionárias e revendedoras de veículos novos ou usados que compram com PIS/Cofins recolhido pelo fabricante.',
'PIS/COFINS – Alargamento da base (Lei 12.973)':'Empresas do lucro real ou presumido com receitas fora da venda de bens e serviços (aluguéis, receitas financeiras, outras receitas).',
'INSS – Verbas indenizatórias':FOLHA,
'INSS – Horas extras e terço de férias':FOLHA,
'INSS – Folha líquida':FOLHA,
'RAT – Verbas sem risco':FOLHA,
'INSS – Reclamação trabalhista':'Empresas que pagaram condenações ou acordos trabalhistas e recolheram INSS sobre parcelas indenizatórias.',
'Contribuição de terceiros – 20 salários mínimos':FOLHA+' Tese em queda: confirmar viabilidade antes.',
'PIS/COFINS – Descontos varejistas':'Varejistas e postos do lucro real que recebem descontos, bonificações ou verbas de fornecedores.',
'PIS/COFINS – Custo de aquisição (ICMS/IPI)':'Empresas do lucro real (não cumulativo) que tomam créditos de PIS/Cofins sobre compras de mercadorias e insumos.',
'Reajuste Tabela SUS':'Hospitais, clínicas, laboratórios e entidades filantrópicas (Santas Casas, APAEs) que atendem pelo SUS. Vale para qualquer regime tributário.',
'Eleitoral (partidos)':'Partidos políticos e diretórios.',
'IRPJ/CSLL – Adicional 10% Lucro Presumido (LC 224/25)':'Empresas do lucro presumido (prestadores de serviço, comércio, postos, saúde, construção).',
'IRPJ/CSLL – Lei 12.973':'Empresas do lucro presumido que calculam IRPJ e CSLL sobre a receita bruta.',
'IRPJ/CSLL – Exclusão ICMS/ISS (Lei 12.973)':'Empresas do lucro presumido que pagam ICMS ou ISS sobre a receita bruta.',
'ICMS – Substituição tributária':'Contribuintes substituídos de ICMS-ST (varejo, combustíveis, bebidas, autopeças). Depende da legislação de cada estado.',
'ICMS – Seletividade (energia/telecom/combustíveis)':'Qualquer empresa com conta relevante de energia elétrica, telecomunicações ou combustíveis. Depende da legislação estadual e da modulação.',
'ISS – Base de cálculo':'Prestadoras de serviço com ISS calculado sobre valores que não são receita própria. Depende da lei de cada município.',
'Taxa SELIC (IRPJ/CSLL e PIS/COFINS)':'Empresas do lucro real ou presumido que receberam restituição ou compensação de tributos corrigida pela SELIC.',
'Incentivos fiscais (IRPJ/CSLL/PIS/COFINS)':'Empresas do lucro real com benefícios fiscais de ICMS (isenção, redução de base, crédito presumido). Tese em queda: confirmar viabilidade antes.',
'PIS/COFINS – Álcool anidro':'Distribuidoras e revendedores de combustíveis (gasolina C com álcool anidro misturado).',
'Não limitação da compensação':'Empresas com crédito judicial transitado em julgado e limite de compensação mensal imposto pela Receita.',
'PIS/COFINS – Imunidade/ST/PPE (legado)':'Tese antiga: avaliar caso a caso.',
'PIS/COFINS – Receitas/aplicações financeiras':'Empresas do lucro real com receitas financeiras relevantes.',
'Reclamação trabalhista':'Defesa trabalhista: qualquer empregador.',
'Execução fiscal / auto de infração (defesa)':'Defesa: empresas com débitos ou autuações fiscais.',
'IPI – Pauta/descontos incondicionais (legado)':'Tese antiga: avaliar caso a caso.',
'IRPJ – Dedução PAT':'Empresas do lucro real inscritas no Programa de Alimentação do Trabalhador.',
'INSS – SAT/Pró-labore/Sal. educação (legado)':'Tese antiga: avaliar caso a caso.',
'Crédito eleitoral (rádio/TV)':'Emissoras de rádio e TV que cederam horário eleitoral gratuito.',
'Finsocial / PIS 95-98 (legado)':'Tese antiga: avaliar caso a caso.',
'PIS/COFINS – Monofásico':'Revendedores de produtos monofásicos (combustíveis, medicamentos, autopeças, bebidas, cosméticos). Confirmar o regime: real, presumido e Simples têm tratamentos diferentes.',
'SINCOR (ICMS)':'Tese antiga de ICMS: avaliar caso a caso.',
'Pacote folha (INSS verbas, horas extras/terço, RAT, reclamação)':FOLHA,
}
if __name__=='__main__':
  code=open(__file__).read()
  for f in ['teses','cross_fam','novos']:
    d=json.load(open(f'dash/{f}.json'))
    for r in d['rows']: r['aplica']=A.get(r['familia'],'')
    miss=[r['familia'] for r in d['rows'] if not r['aplica']]; assert not miss, miss
    d['meta'].append({'label':'aplica.py','value':code,'type':'code','lang':'python'})
    json.dump(d,open(f'dash/{f}.json','w'),ensure_ascii=False)
  print('ok')
