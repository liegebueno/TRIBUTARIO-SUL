# Gera docs/index.html: versão autônoma do painel para o GitHub Pages.
# Lê painel/index.html e painel/dados/*.json; os dados ficam em docs/dados/.
import json, os, re, shutil, sys
repo = sys.argv[1]
src = open(os.path.join(repo, 'painel/index.html'), encoding='utf-8').read()
src = re.sub(r'<meta name="dash-[^"]+"[^>]*>\s*', '', src)
dados = sorted(f[:-5] for f in os.listdir(os.path.join(repo, 'painel/dados')) if f.endswith('.json'))
out = os.path.join(repo, 'docs'); os.makedirs(os.path.join(out, 'dados'), exist_ok=True)
for f in dados:
    d = json.load(open(os.path.join(repo, 'painel/dados', f + '.json'), encoding='utf-8'))
    json.dump(d['rows'], open(os.path.join(out, 'dados', f + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
shim = r'''
<script>
// Pequeno substituto do ambiente de painéis do Claude: carrega os JSON de ./dados e redesenha.
(function(){
  const store = {}, calcs = {}, draws = {}, onData = [];
  const IDS = %IDS%;
  IDS.forEach(id => store[id] = {status:'loading', data:[]});
  function data(id){
    if (calcs[id]) {
      const c = calcs[id]; const ins = c.inputs.map(i => data(i));
      if (ins.some(x => x.status === 'error')) return {status:'error', data:null};
      if (ins.some(x => x.status !== 'ok')) return {status:'loading', data:null};
      try { return {status:'ok', data: c.fn(...ins.map(x => x.data))}; } catch(e){ console.error(e); return {status:'error', data:null}; }
    }
    return store[id] || {status:'missing', data:[]};
  }
  function runDraw(name){ document.querySelectorAll('[data-draw="'+name+'"]').forEach(el => { try { draws[name](el); } catch(e){ console.error('draw '+name, e); } }); }
  function runAll(){ onData.forEach(f => { try{f();}catch(e){console.error(e);} }); Object.keys(draws).forEach(runDraw); }
  window.dash = {
    data, colors: ['#2563eb','#0d9488','#d97706','#7c3aed','#db2777','#65a30d'],
    calc(id, o){ calcs[id] = o; }, loader(){}, 
    draw(name, fn){ if (fn === undefined) return runDraw(name); draws[name] = typeof fn === 'function' ? fn : (el => fn.update ? fn.update(el, fn.mount ? fn.mount(el) : null) : null); },
    onData(fn){ onData.push(fn); }, params(){ return {}; }, setParams(){}, resetParams(){}, setLink(){}, refresh(){}
  };
  window.__dashStart = function(){
    runAll();
    Promise.all(IDS.map(id => fetch('dados/'+id+'.json').then(r => { if(!r.ok) throw new Error(id); return r.json(); })
      .then(rows => { store[id] = {status:'ok', data: rows}; }).catch(e => { console.error(e); store[id] = {status:'error', data:[]}; })))
      .then(runAll);
    let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(runAll, 150); });
  };
})();
</script>'''.replace('%IDS%', json.dumps(dados))
head = '''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Teses PJ — panorama nacional e prognóstico para o Sul</title>
<script src="https://cdn.jsdelivr.net/npm/d3@7/dist/d3.min.js"></script>
<style>
:root{--color-fg:#1f2328;--color-fg-muted:#59636e;--color-bg:#ffffff;--color-panel:#f6f8fa;--color-border-line:#d1d9e0;--color-ok:#1a7f37;--color-warn:#bf8700;--color-bad:#cf222e;
--font-anthropic-sans:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;--font-anthropic-serif:Georgia,"Times New Roman",serif;
--cds-font-size-caption:12.5px;--cds-font-size-body:15px;--cds-font-size-heading:18px;--cds-font-size-title:28px;--cds-font-weight-medium:600;
--cds-gap-xs:4px;--cds-gap-sm:8px;--cds-gap-md:12px;--cds-gap-lg:16px;--cds-gap-xl:28px;--cds-pad-md:12px;--cds-pad-lg:16px;--cds-radius:8px;
--cds-chart-muted:#c4cbd3;--cds-chart-status-critical:#cf222e;--cds-chart-grid:#e6eaef;--cds-chart-axis:#9aa4ae;--cds-chart-reference:#9aa4ae;
--cds-surface-popover:#ffffff;--cds-border:#d1d9e0;--cds-shadow-popover:0 4px 14px rgba(0,0,0,.12);--cds-text-secondary:#59636e}
@media (prefers-color-scheme: dark){:root{--color-fg:#e6edf3;--color-fg-muted:#9198a1;--color-bg:#0d1117;--color-panel:#151b23;--color-border-line:#30363d;--cds-chart-muted:#3d444d;--cds-chart-grid:#21262d;--cds-surface-popover:#151b23;--cds-border:#30363d;--cds-text-secondary:#9198a1}}
body{margin:0;background:var(--color-bg);color:var(--color-fg)}
#dash-root{max-width:1200px;margin:0 auto;padding:28px 20px 60px}
.dash-select{font:inherit;font-size:13px;padding:4px 8px;border:1px solid var(--color-border-line);border-radius:6px;background-color:var(--color-panel);color:var(--color-fg)}
.rodape{margin-top:32px;font-size:12px;color:var(--color-fg-muted)}
</style>
''' + shim + '''
</head><body><div id="dash-root">
'''
tail = '''
<p class="rodape">Dados: exportação de processos do escritório e análise publicada em github.com/liegebueno/TRIBUTARIO-SUL. Versão estática do painel.</p>
</div>
<script>window.__dashStart();</script>
</body></html>'''
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(head + src + tail)
open(os.path.join(out, '.nojekyll'), 'w').close()
print('ok', len(dados), 'datasets')
