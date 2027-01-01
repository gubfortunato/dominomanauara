# 01/01 (dono): as notas do NPS dos ultimos dias, anonimas. So SELECT
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request, urllib.error
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
M = "date((%s - 14400000) / 1000, 'unixepoch')"
P = M % 'pago_em'
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
def z(t,sql): add(t, q(sql)); time.sleep(4)
z('nps', "SELECT criado, nota, classe, versao, socio, gatilho, q, completo, aparelho IS NOT NULL AS topou, status, obs IS NOT NULL AS obs, respondido FROM nps WHERE nota IS NOT NULL ORDER BY criado")
z('visto', "SELECT dia, gatilho, socio, n FROM nps_visto WHERE dia >= '2026-12-29' ORDER BY dia")
z('falhas', "SELECT * FROM falhas ORDER BY rowid DESC LIMIT 15")
add('hora', [time.strftime('%d/%m %H:%M', time.gmtime(time.time() - 14400))])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
