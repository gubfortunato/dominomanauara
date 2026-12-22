# 22/12: numeros do Desafio das Confrarias para planejar 2027 (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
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
H0 = "date((pago_em - 14400000) / 1000, 'unixepoch') = '2026-12-21'"


SP = "NOT EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = x.aparelho AND p.ate > strftime('%s','now')*1000)"
U = "(SELECT dia, aparelho, SUM(r) r, SUM(a) a, SUM(o) o FROM (SELECT dia, aparelho, publicas r, partidas a, 0 o FROM limites UNION ALL SELECT dia, aparelho, 0, 0, n FROM offline_uso) GROUP BY dia, aparelho)"
add('por dia, sem plano: jogou / rapida 5 / amigos 2 / offline 3 / algum / os tres', q(f"SELECT dia, COUNT(*) n, SUM(r>=5) rapida, SUM(a>=2) amigos, SUM(o>=3) offline, SUM(r>=5 OR a>=2 OR o>=3) algum, SUM(r>=5 AND o>=3) rapida_e_offline, SUM(r>=5 AND a>=2 AND o>=3) tres FROM {U} x WHERE (r+a+o)>0 AND {SP} GROUP BY dia ORDER BY dia"))
add('pessoas nos dias guardados', q(f"SELECT COUNT(*) n, SUM(algum) algum, SUM(rapida) rapida, SUM(offl) offl, SUM(dois) rapida_e_offline, SUM(tres) tres FROM (SELECT aparelho, MAX(r>=5 OR a>=2 OR o>=3) algum, MAX(r>=5) rapida, MAX(o>=3) offl, MAX(r>=5 AND o>=3) dois, MAX(r>=5 AND a>=2 AND o>=3) tres FROM {U} WHERE (r+a+o)>0 GROUP BY aparelho) x WHERE {SP}"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
