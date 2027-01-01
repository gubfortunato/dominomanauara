# opiniao: quantas vezes apareceu. So SELECT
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
z('visto', "SELECT gatilho, socio, SUM(n) AS n FROM nps_visto GROUP BY gatilho, socio ORDER BY n DESC")
z('resp', "SELECT gatilho, socio, COUNT(*) AS n FROM nps GROUP BY gatilho, socio ORDER BY n DESC")
z('visto_dia', "SELECT dia, SUM(n) AS n FROM nps_visto WHERE gatilho != 'mais' GROUP BY dia ORDER BY dia")
z('resp_dia', "SELECT date((criado - 14400000)/1000, 'unixepoch') AS dia, COUNT(*) AS n FROM nps WHERE gatilho != 'mais' GROUP BY dia ORDER BY dia")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
