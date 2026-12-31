# 31/12 (dono): quando terminam os ultimos presentes de Natal. So SELECT, so totais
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
FN = "n.aparelho NOT LIKE 'teste-%' AND n.aparelho NOT IN (SELECT da.aparelho FROM dono_aparelhos da)"
F2 = "strftime('%Y-%m-%d %H:%M', (n.ate - 14400000) / 1000, 'unixepoch')"
PG = "EXISTS (SELECT 1 FROM pedidos o WHERE o.aparelho = n.aparelho AND o.status = 'pago' AND o.pago_em > n.em)"
z('fim_presente', f"SELECT n.via = 'passe' AS passe, {F2} AS fim, COUNT(*) AS n, SUM(p.ate = n.ate) AS so_presente, SUM({PG}) AS comprou, SUM(EXISTS (SELECT 1 FROM jogadores j WHERE j.aparelho = n.aparelho AND j.ultimo > {A} - 172800000)) AS abriu_48h FROM natal_presente n LEFT JOIN planos p ON p.aparelho = n.aparelho WHERE {FN} GROUP BY passe, fim ORDER BY passe, fim")
z('dados_em', f"SELECT MIN(strftime('%d %H:%M', (n.em - 14400000) / 1000, 'unixepoch')) AS primeiro, MAX(strftime('%d %H:%M', (n.em - 14400000) / 1000, 'unixepoch')) AS ultimo, COUNT(*) AS n FROM natal_presente n WHERE {FN}")
z('valendo', f"SELECT COUNT(*) AS n FROM natal_presente n JOIN planos p ON p.aparelho = n.aparelho AND p.ate = n.ate WHERE {FN} AND n.via <> 'passe' AND n.ate > {A}")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
