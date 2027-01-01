# 01/01 (dono): saidas no meio da partida, so totais. So SELECT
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
z('rel', "SELECT dia, dados FROM relatorios WHERE dia >= '2026-12-22' ORDER BY dia")
z('funil', "SELECT dia, passo, modo, n FROM funil_uso WHERE dia >= '2026-12-26' AND (passo LIKE '%sai%' OR passo LIKE '%aband%' OR passo LIKE '%robo%' OR passo LIKE '%substit%' OR passo LIKE '%conex%' OR passo LIKE 'rap%') ORDER BY dia, passo")
z('passos', "SELECT passo, SUM(n) AS n FROM funil_uso WHERE dia >= '2026-12-28' GROUP BY passo ORDER BY n DESC LIMIT 120")
z('robo', "SELECT dia, COUNT(*) AS gente, SUM(n) AS n FROM calcada_robo WHERE dia >= '2026-12-22' GROUP BY dia ORDER BY dia")
z('online_hora', "SELECT dia, hora, online, offline FROM jogo_hora WHERE dia >= '2026-12-26' AND hora IN (0, 1, 2, 20, 21, 22) ORDER BY dia, hora")
z('mesas', "SELECT dia, tipo, n FROM mesas_dia WHERE dia >= '2026-12-26' ORDER BY dia, tipo")
z('tempo', "SELECT dia, k, n FROM tempo_uso WHERE dia >= '2026-12-18' ORDER BY dia, k")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
