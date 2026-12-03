# 02/12 (só leitura): quantos pedidos de cada plano viram pagamento e quantos ficam pelo caminho (últimos 30 dias), para
# comparar o plano avulso com a assinatura no cartão. Só contagens.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== checkout por plano (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
AG = "(strftime('%s','now') * 1000)"
L.append('== pedidos (30 dias) por produto e status')
L.append(json.dumps(q(f"SELECT produto, status, COUNT(*) AS n FROM pedidos WHERE criado_em > {AG} - 30*86400000 GROUP BY produto, status ORDER BY produto, n DESC")))
L.append('== assinaturas (30 dias) por produto e status')
L.append(json.dumps(q(f"SELECT produto, status, COUNT(*) AS n FROM assinaturas WHERE criado_em > {AG} - 30*86400000 GROUP BY produto, status ORDER BY produto, n DESC")))
L.append('== das assinaturas que desistiram: quantos aparelhos pagaram outro plano depois')
L.append(json.dumps(q(f"""SELECT COUNT(DISTINCT s.aparelho) AS desistiram, COUNT(DISTINCT CASE WHEN EXISTS (SELECT 1 FROM pedidos p WHERE p.aparelho = s.aparelho AND p.status = 'pago' AND p.pago_em > s.criado_em) THEN s.aparelho END) AS pagaram_depois
  FROM assinaturas s WHERE s.status = 'desistiu' AND s.criado_em > {AG} - 30*86400000""")))
open(OUT, 'a').write('\n'.join(L) + '\n')
