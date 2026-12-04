# 03/12 (só leitura; dono pediu análise de um plano de conversão): pedidos por produto desde o início da cobrança
# (05/11) e nos últimos 14 dias: abertos (checkout iniciado) × pagos, valor pago. Só totais, sem aparelho.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = ['== vendas por produto (só totais)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
A = int(time.time() * 1000); D = 86400000
FORA = "(aparelho IS NULL OR (aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)))"
for t, desde in (('desde 05/11', 1793847600000), ('últimos 14 dias', A - 14 * D), ('últimos 7 dias', A - 7 * D)):
    L.append('== ' + t)
    L.append(json.dumps(q(f"SELECT produto, COUNT(*) AS pedidos, SUM(status = 'pago' OR pago_em IS NOT NULL) AS pagos, ROUND(SUM(CASE WHEN pago_em IS NOT NULL THEN valor ELSE 0 END), 2) AS valor_pago FROM pedidos WHERE criado_em > {desde} AND {FORA} GROUP BY produto ORDER BY pagos DESC"), ensure_ascii=False))
L.append('== sócios com plano valendo agora'); L.append(json.dumps(q(f"SELECT COUNT(*) AS n FROM planos WHERE ate > {A} AND aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"), ensure_ascii=False))
L.append('== jogadores ativos (abriram nos últimos 7 e 30 dias, adultos e menores juntos)'); L.append(json.dumps(q(f"SELECT SUM(ultimo > {A - 7 * D}) AS d7, SUM(ultimo > {A - 30 * D}) AS d30 FROM jogadores WHERE jogou = 1 AND aparelho NOT LIKE 'teste-%'"), ensure_ascii=False))
open(OUT, 'a').write('\n'.join(L) + '\n')
