# 01/01 (dono): movimento da virada, so totais por hora. So SELECT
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
z('hora', "SELECT dia, hora, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia >= '2026-12-30' GROUP BY dia, hora ORDER BY dia, hora")
z('dias', "SELECT dia, COUNT(*) AS gente, SUM(n) AS partidas FROM partidas_dia WHERE dia >= '2026-12-28' GROUP BY dia ORDER BY dia")
z('vivo', "SELECT * FROM vivo_dia ORDER BY rowid DESC LIMIT 4")
z('sup', f"SELECT COUNT(*) AS n, MAX(criado) AS ult FROM suporte_msgs WHERE criado > {A} - 86400000")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
