# 21/12: conferência da auditoria (2). Só SELECT, só totais (nenhum nome, código ou aparelho sai). Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000); D = 86400000
add('gente por hora, 20h a 22h', q("SELECT dia, hora, COUNT(*) AS n FROM acessos_hora WHERE dia IN ('2026-12-10','2026-12-15','2026-12-16','2026-12-17','2026-12-18') AND hora BETWEEN 20 AND 22 GROUP BY dia, hora ORDER BY dia, hora"))
add('funil 17/12', q("SELECT dia, passo, modo, n FROM funil_uso WHERE dia IN ('2026-12-16','2026-12-17') AND passo LIKE '%fim%' ORDER BY dia, passo, modo"))
SEM = "NOT EXISTS (SELECT 1 FROM assinaturas s WHERE s.aparelho = p.aparelho AND s.status = 'ativa')"
AV = "EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho)"
base = f"FROM planos p WHERE p.ate > {A} AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND {SEM}"
add('vencem sem renovar sozinho', q(f"SELECT SUM(p.ate <= {A + 7*D}) AS em_7, SUM(p.ate <= {A + 7*D} AND NOT {AV}) AS em_7_sem_aviso, SUM(p.ate <= {A + 15*D}) AS em_15, SUM(p.ate <= {A + 30*D}) AS em_30, SUM(p.ate <= {A + 30*D} AND NOT {AV}) AS em_30_sem_aviso, COUNT(*) AS total {base}"))
add('quem venceu nos ultimos 30 dias: tinha aviso?', q(f"SELECT COUNT(*) AS n, SUM({AV}) AS com_aviso FROM planos p WHERE p.ate <= {A} AND p.ate > {A - 30*D} AND p.aparelho NOT LIKE 'teste-%'"))
add('renovacao: venceram ou renovaram em 30 dias', q(f"SELECT COUNT(DISTINCT aparelho) AS pagaram_2_vezes_ou_mais FROM (SELECT aparelho FROM pedidos WHERE status = 'pago' GROUP BY aparelho HAVING COUNT(*) >= 2)"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
