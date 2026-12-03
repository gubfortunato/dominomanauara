# 02/12 (só leitura): o mesmo que checkout.py, separando os aparelhos de teste ('teste-...'). Só contagens.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== checkout sem os aparelhos de teste (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
AG = "(strftime('%s','now') * 1000)"
L.append('== pedidos (30 dias): teste x real, por status')
L.append(json.dumps(q(f"SELECT (aparelho LIKE 'teste-%') AS teste, status, COUNT(*) AS n FROM pedidos WHERE criado_em > {AG} - 30*86400000 GROUP BY teste, status ORDER BY teste, n DESC")))
L.append('== pedidos reais (30 dias) por produto e status')
L.append(json.dumps(q(f"SELECT produto, status, COUNT(*) AS n FROM pedidos WHERE criado_em > {AG} - 30*86400000 AND aparelho NOT LIKE 'teste-%' GROUP BY produto, status ORDER BY produto, n DESC")))
L.append('== assinaturas reais (30 dias) por status')
L.append(json.dumps(q(f"SELECT produto, status, COUNT(*) AS n FROM assinaturas WHERE criado_em > {AG} - 30*86400000 AND aparelho NOT LIKE 'teste-%' GROUP BY produto, status ORDER BY produto, n DESC")))
open(OUT, 'a').write('\n'.join(L) + '\n')
