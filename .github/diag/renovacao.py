# 02/12 (só leitura): renovação dos sócios. Dos que vencem nos próximos 13 dias, quantos recebem aviso no celular; e, dos
# planos que já venceram, quantos renovaram (pagaram de novo). Só contagens.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== renovação (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
AG = "(strftime('%s','now') * 1000)"
L.append('== vencem em até 13 dias: total, com aviso no celular ligado, abriram o app nos últimos 3 dias')
L.append(json.dumps(q(f"""SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho)) AS com_aviso,
  SUM(EXISTS (SELECT 1 FROM jogadores j WHERE j.aparelho = p.aparelho AND j.ultimo > {AG} - 3*86400000)) AS ativos_3d
  FROM planos p WHERE p.ate > {AG} AND p.ate < {AG} + 13*86400000""")))
L.append('== pedidos pagos por aparelho: quantos sócios já pagaram mais de uma vez')
L.append(json.dumps(q("SELECT vezes, COUNT(*) AS aparelhos FROM (SELECT aparelho, COUNT(*) AS vezes FROM pedidos WHERE status = 'pago' GROUP BY aparelho) GROUP BY vezes ORDER BY vezes")))
L.append('== venceram (ate no passado): quantos voltaram a ter plano ativo depois')
L.append(json.dumps(q(f"SELECT COUNT(*) AS vencidos FROM planos WHERE ate <= {AG}")))
L.append('== produtos pagos (últimos 30 dias)')
L.append(json.dumps(q(f"SELECT produto, COUNT(*) AS n, ROUND(SUM(valor),2) AS valor FROM pedidos WHERE status = 'pago' AND pago_em > {AG} - 30*86400000 GROUP BY produto ORDER BY n DESC")))
open(OUT, 'a').write('\n'.join(L) + '\n')
