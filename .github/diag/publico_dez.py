# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
JS = r"""
const { webkit, devices } = require('playwright');
(async () => {
  const b = await webkit.launch(); const ctx = await b.newContext({ ...devices['iPhone 13'], locale: 'pt-BR', timezoneId: 'America/Manaus' }); const pg = await ctx.newPage(); const er = [];
  pg.on('pageerror', e => er.push(String(e).slice(0, 200)));
  const u = 'https://dominomanauara.com.br/';
  await pg.goto(u); await pg.evaluate(() => { const l = { 'dmz-id': 'teste-publicacao-webkit-01', 'dmz-perfil': JSON.stringify({ name: 'Teste', av: 'a1', idade: 'maior' }), 'dmz-boasvindas': '1', 'dmz-arrumar-dica': '1', 'dmz-pedras-vistas': '1', 'dmz-nome-pedido': String(Date.now()), 'dmz-instalar-visto': String(Date.now()) }; for (const k in l) localStorage.setItem(k, l[k]); });
  await pg.goto(u); await pg.waitForTimeout(3000);
  await pg.evaluate(() => { const e = document.querySelector('#enterBtn'); if (e && e.offsetParent) e.click(); }); await pg.waitForTimeout(8000);
  const est = () => pg.evaluate(() => { const c = document.querySelector('#cpaRnk'), r = c ? c.getBoundingClientRect() : {}; return { v: APP_BUILD, tela: screen, folha: sheetKind, tm: !!TM.desafio, camp: !!campeaFinal(), hidden: c && c.hidden, disp: c && getComputedStyle(c).display, y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), tx: c && c.textContent.slice(0, 80) }; });
  const out = { inicio: await est() }; await pg.evaluate(() => { try { closeSheet(); } catch (e) {} irAba('ranking'); }); await pg.waitForTimeout(3000);
  out.ranking = await est(); out.er = er; await pg.screenshot({ path: '/tmp/rk.jpg', type: 'jpeg', quality: 40, scale: 'css' });
  console.log(JSON.stringify(out)); await b.close();
})().catch(e => { console.log(JSON.stringify({ falha: String(e).slice(0, 400) })); process.exit(0); });
"""
import os, base64
os.makedirs('/tmp/wk', exist_ok=True); open('/tmp/wk/t.js', 'w').write(JS)
r = subprocess.run('cd /tmp/wk && npm init -y >/dev/null 2>&1 && npm i playwright@latest >/dev/null 2>&1 && npx playwright install --with-deps webkit >/tmp/wk/inst.txt 2>&1; node t.js', shell=True, capture_output=True, text=True, timeout=540)
add('inst', [{'fim': open('/tmp/wk/inst.txt').read()[-500:]}])
ult = (r.stdout.strip().split('\n') or [''])[-1]
try: add('webkit', [json.loads(ult)])
except Exception: add('webkit', [{'saida': (r.stdout + r.stderr)[-600:]}])
try: add('imagem', [{'b64': base64.b64encode(open('/tmp/rk.jpg', 'rb').read()).decode()}])
except Exception as e: add('imagem', [{'erro': repr(e)}])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
