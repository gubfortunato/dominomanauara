# 31/12 (dono): movimento e vendas por dia. So SELECT, so totais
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
z('abriu', "SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia >= '2026-11-22' GROUP BY dia ORDER BY dia")
z('jogou', "SELECT dia, COUNT(*) AS gente, SUM(n) AS partidas FROM partidas_dia WHERE dia >= '2026-11-22' GROUP BY dia ORDER BY dia")
z('vendas', f"SELECT {P} AS dia, COUNT(*) AS n FROM pedidos WHERE status = 'pago' AND pago_em > {A} - 40 * 86400000 AND {FORA} GROUP BY dia ORDER BY dia")
z('dom_hora', "SELECT hora, COUNT(*) AS n FROM acessos_hora WHERE dia IN ('2026-12-06','2026-12-13','2026-12-20') GROUP BY hora ORDER BY hora")
z('seg_hora', "SELECT hora, COUNT(*) AS n FROM acessos_hora WHERE dia IN ('2026-12-07','2026-12-14','2026-12-21') GROUP BY hora ORDER BY hora")
z('convites_dia', f"SELECT {M % 'em'} AS dia, COUNT(*) AS n FROM convites WHERE em > {A} - 40 * 86400000 GROUP BY dia ORDER BY dia")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
