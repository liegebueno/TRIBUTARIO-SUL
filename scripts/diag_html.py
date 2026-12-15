# Gera Diagnóstico e Consultas registradas no layout do sistema do escritório (HTML -> PDF pelo Chrome).
import json, sys, os, re, html, base64
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
LOGO='data:image/png;base64,'+base64.b64encode(open(os.path.join(HERE,'tpl/logo.png'),'rb').read()).decode()
FONT='file:///usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf'
e=lambda s: html.escape(str(s))
CSS='''
@font-face{font-family:'OS';src:url("__FONT__");font-weight:300 800}
@page{size:A4 landscape;margin:18mm 16mm 14mm 16mm}
*{box-sizing:border-box}
body{margin:0;font-family:'OS',sans-serif;font-stretch:100%;color:#3a3a3a;font-size:12.5px}
.top{display:flex;justify-content:space-between;align-items:center;padding-bottom:16px;border-bottom:1px solid #c1c1c1}
.top img{height:30px}
.top .dt{color:#bdb9b9;font-size:12.5px}
h1{color:#00654f;font-size:15px;font-weight:700;margin:22px 0 8px}
h2{color:#00654f;font-size:12px;font-weight:700;margin:0 0 14px}
.c h1,.c h2{text-align:center}
.cad div{font-size:12.5px;line-height:23px;color:#2b2b2b}
.cad b{font-weight:700}
.box{border:1px solid #c9c9c9;border-radius:4px;margin-top:22px;overflow:hidden}
table{width:100%;border-collapse:collapse}
.band td{background:#44c68e;color:#fff;font-weight:700;font-size:13px;padding:11px 12px;letter-spacing:.2px}
.hd td{background:#21755f;color:#fff;font-weight:700;font-size:11px;letter-spacing:.8px;padding:13px 12px}
.row td{vertical-align:top;padding:14px 12px 14px 12px;line-height:1.55;background:#fff}
.row td.m{width:25%;color:#21755f;font-weight:700;border-right:1px solid #c9c9c9}
.row td.r{text-align:justify}
.obs td{background:#eef6f2;padding:11px 12px;font-size:11.5px;border-top:1px solid #dfe8e3;border-bottom:1px solid #dfe8e3}
.obs b{color:#919191;font-weight:700;font-size:10.5px;letter-spacing:.8px;margin-right:6px}
tr{break-inside:avoid}
.ct{border:1px solid #dcdcdc;border-radius:5px;overflow:hidden;margin-top:6px}
.ct th{background:#21755f;color:#fff;font-weight:700;font-size:11px;letter-spacing:.8px;text-align:left;padding:13px 12px}
.ct td{padding:14px 12px;vertical-align:top;border-top:1px solid #e3e3e3;border-right:1px solid #e3e3e3;line-height:1.5}
.ct td:last-child{border-right:0}
.ct td.t{color:#21755f;font-weight:700}
.foot{text-align:center;margin-top:8px;padding-bottom:16px;border-bottom:1px solid #c1c1c1}
.foot a{color:#0000ee;font-size:12px}
.c .foot{margin-top:22px}
'''.replace('__FONT__',FONT)
def head(data): return f'<div class="top"><img src="{LOGO}"><span class="dt">{e(data)}</span></div>'
FOOT='<div class="foot"><a href="https://www.monteiro.adv.br">WWW.MONTEIRO.ADV.BR</a></div>'
def oportunidades(s):
    h=[head(s['data']), '<h1>DIAGNÓSTICO</h1>', f'<h2>{e(s["nome"])}</h2>', '<div class="cad">']
    h+=[f'<div><b>{e(k)}:</b> {e(v)}</div>' for k,v in s['cadastro']]+['</div>']
    for titulo, rows in s['secoes']:
        t=[f'<div class="box"><table><tr class="band"><td colspan="2">{e(titulo)}</td></tr><tr class="hd"><td>MATERIA</td><td>RESUMO</td></tr>']
        for r in rows:
            t.append(f'<tr class="row"><td class="m">{e(r["materia"])}</td><td class="r">{e(r["resumo"])}</td></tr>')
            t.append(f'<tr class="obs"><td colspan="2"><b>OBSERVAÇÃO:</b> {e(r.get("obs") or "Não informada")}</td></tr>')
        t.append('</table></div>'); h+=t
    h.append(FOOT)
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(h)}</body></html>'
def consultas(s):
    h=[head(s['data']), '<div class="c"><h1>CONSULTAS REGISTRADAS</h1>', f'<h2>{e(s["nome"])} - {e(s["cnpj_arquivo"])}</h2>',
       '<div class="ct"><table><tr><th style="width:28%">TESE</th><th style="width:14%">STATUS</th><th style="width:18%">DECISÃO</th><th style="width:20%">NÚMERO DA AÇÃO</th><th>DATA DA AÇÃO</th></tr>']
    for r in s['consultas']:
        num=re.sub(r'\D','',r[3])
        h.append(f'<tr><td class="t">{e(r[0])}</td><td>{e(r[1])}</td><td>{e(r[2])}</td><td>{num}</td><td>{e(r[4])}</td></tr>')
    h+=['</table></div>', FOOT, '</div>']
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(h)}</body></html>'
def build(spec, outdir):
    s=json.load(open(spec, encoding='utf-8')); c=s['cnpj_arquivo']
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page()
        for name,fn in (('oportunidades',oportunidades),('consultas',consultas)):
            hp=os.path.join(os.path.abspath(outdir),f'{name}-{c}.html'); open(hp,'w',encoding='utf-8').write(fn(s))
            pg.goto('file://'+hp); pg.wait_for_timeout(300)
            pg.pdf(path=os.path.join(outdir,f'{name}-{c}.pdf'), format='A4', landscape=True, print_background=True, prefer_css_page_size=True)
            os.remove(hp)
        b.close()
if __name__=='__main__': build(sys.argv[1], sys.argv[2])
