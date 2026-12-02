# 02/12 (só leitura): quantos sócios vencem nos próximos dias, e quantos deles têm assinatura (renova sozinha). Só contagens.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== vencimentos dos sócios (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
AG = "(strftime('%s','now') * 1000)"
L.append('== ativos agora, por quando vencem (dias a partir de hoje) e se têm assinatura')
L.append(json.dumps(q(f"""SELECT CASE WHEN p.ate < {AG} + 7*86400000 THEN '0-6 dias' WHEN p.ate < {AG} + 14*86400000 THEN '7-13 dias' WHEN p.ate < {AG} + 31*86400000 THEN '14-30 dias' ELSE '31+ dias' END AS vence,
  COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM assinaturas a WHERE a.aparelho = p.aparelho AND a.status = 'ativa')) AS com_assinatura
  FROM planos p WHERE p.ate > {AG} GROUP BY vence ORDER BY MIN(p.ate)""")))
L.append('== já venceram (não estão ativos): total e nos últimos 7 dias')
L.append(json.dumps(q(f"SELECT COUNT(*) AS vencidos, SUM(ate > {AG} - 7*86400000) AS ult_7_dias FROM planos WHERE ate <= {AG}")))
L.append('== status das assinaturas'); L.append(json.dumps(q("SELECT status, COUNT(*) AS n FROM assinaturas GROUP BY status")))
open(OUT, 'a').write('\n'.join(L) + '\n')
