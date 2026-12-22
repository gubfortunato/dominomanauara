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
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, locale: 'pt-BR', timezoneId: 'America/Manaus', userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1' });
  const pg = await ctx.newPage(); const v = [];
  pg.on('response', async r => { if (/umami/.test(r.url())) { let t = ''; try { t = (await r.text()).slice(0, 300); } catch (e) {} v.push({ u: r.url().slice(0, 60), m: r.request().method(), s: r.status(), t: r.url().endsWith('.js') ? t.length : t }); } });
  pg.on('requestfailed', r => { if (/umami/.test(r.url())) v.push({ u: r.url(), falhou: r.failure() && r.failure().errorText }); });
  await pg.goto('https://dominomanauara.com.br/'); await pg.waitForTimeout(9000);
  console.log(JSON.stringify({ v, tem: await pg.evaluate(() => !!(window.umami && window.umami.track)), sem: await pg.evaluate(() => { try { return semContar(); } catch (e) { return String(e); } }) })); await b.close();
})().catch(e => { console.log(JSON.stringify({ falha: String(e).slice(0, 400) })); process.exit(0); });
"""
import os
os.makedirs('/tmp/wk', exist_ok=True); open('/tmp/wk/t.js', 'w').write(JS)
r = subprocess.run('cd /tmp/wk && npm init -y >/dev/null 2>&1 && npm i playwright@latest >/dev/null 2>&1 && npx playwright install --with-deps chromium >/tmp/wk/inst.txt 2>&1; node t.js', shell=True, capture_output=True, text=True, timeout=540)
ult = (r.stdout.strip().split('\n') or [''])[-1]
try: add('umami', json.loads(ult).get('v') or [json.loads(ult)]); add('umami2', [{k: x for k, x in json.loads(ult).items() if k != 'v'}])
except Exception: add('umami', [{'saida': (r.stdout + r.stderr)[-600:]}])
add('vendas de hoje', q("SELECT produto, valor, time((pago_em - 14400000) / 1000, 'unixepoch') AS hora FROM pedidos WHERE status = 'pago' AND date((pago_em - 14400000) / 1000, 'unixepoch') = '2026-12-21' ORDER BY pago_em"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
