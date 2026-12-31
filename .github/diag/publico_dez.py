# 31/12 (dono): o placar do ano ao vivo. So SELECT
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
H = "strftime('%d/%m %H:%M', ({} - 14400000) / 1000, 'unixepoch')"
z('ano', f"SELECT (SELECT c.nome FROM calcada c WHERE c.aparelho = r.aparelho AND c.periodo IN ('M2026-11','M2026-12') ORDER BY c.atualizado DESC LIMIT 1) AS nome, SUM(r.pontos) AS pontos, {H.format('MAX(r.atualizado)')} AS ultima, (SELECT {H.format('p.ate')} FROM planos p WHERE p.aparelho = r.aparelho) AS plano_ate FROM calcada r WHERE r.periodo IN ('M2026-11','M2026-12') AND r.pontos > 0 GROUP BY r.aparelho ORDER BY pontos DESC LIMIT 8")
z('dez', f"SELECT r.nome, r.pontos, {H.format('r.atualizado')} AS ultima, (SELECT {H.format('p.ate')} FROM planos p WHERE p.aparelho = r.aparelho) AS plano_ate FROM calcada r WHERE r.periodo = 'M2026-12' AND r.pontos > 0 ORDER BY r.pontos DESC LIMIT 6")
c, t = pega('https://api.gubfort.workers.dev/campeoes')
try: add('tela', [json.loads(t).get('ano2026'), json.loads(t).get('agora')])
except Exception as e: add('tela', [c, t[:200]])
add('hora', [time.strftime('%H:%M', time.gmtime(time.time() - 14400))])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
