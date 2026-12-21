# 21/12: passes curtos e a data em que acabam. Só SELECT, só totais (nenhum nome, código ou aparelho sai). Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
ULT = "(SELECT d.produto FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago' ORDER BY d.pago_em DESC LIMIT 1)"
BASE = f"FROM planos p WHERE p.ate > {A} AND p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
add('planos valendo agora pelo ultimo produto pago', q(f"SELECT {ULT} AS produto, COUNT(*) AS n {BASE} GROUP BY produto ORDER BY n DESC"))
add('passes valendo: dia em que acabam', q(f"SELECT {ULT} AS produto, date((p.ate - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n {BASE} AND {ULT} IN ('aps', 'apq') GROUP BY produto, dia ORDER BY dia"))
add('vendas de passe por dia (21 dias)', q(f"SELECT produto, date((pago_em - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM pedidos WHERE status = 'pago' AND produto IN ('aps', 'apq') AND pago_em > {A - 21 * 86400000} GROUP BY produto, dia ORDER BY dia"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
