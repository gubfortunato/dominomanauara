# 21/12: tamanho do público por situação de plano. Só SELECT, só totais (nenhum nome, código ou aparelho sai). Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000); DIA = 86400000
FORA = "j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
MEN = "EXISTS (SELECT 1 FROM jogadores_nome n WHERE n.aparelho = j.aparelho AND n.menor = 1)"
PL = f"EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = j.aparelho AND p.ate > {A})"
PUSH = "EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = j.aparelho)"
PAGO = "EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = j.aparelho AND d.status = 'pago')"
for d in (1, 2, 7, 14, 30, 90):
    add(f'ativos nos ultimos {d} dias', q(f"""SELECT COUNT(*) AS total, SUM({MEN}) AS menores, SUM({PL}) AS com_plano, SUM(NOT {PL} AND NOT {MEN}) AS sem_plano_adulto,
      SUM(NOT {PL} AND NOT {MEN} AND {PUSH}) AS sem_plano_push, SUM(NOT {PL} AND NOT {MEN} AND {PAGO}) AS ex_pagantes, SUM({PL} AND {PUSH}) AS com_plano_push
      FROM jogadores j WHERE j.ultimo > {A - d * DIA} AND {FORA}"""))
add('novos por dia (14 dias)', q(f"SELECT date((primeiro - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM jogadores j WHERE semente = 0 AND primeiro > {A - 14 * DIA} AND {FORA} GROUP BY dia ORDER BY dia"))
SOCIO = f"""FROM planos p WHERE p.ate > {A} AND p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)
  AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.ate = p.ate AND g.tirado IS NULL AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = 'pago'))"""
add('socios pagantes agora', q(f"SELECT COUNT(DISTINCT p.codigo) AS pessoas, COUNT(*) AS aparelhos, SUM(EXISTS (SELECT 1 FROM assinaturas s WHERE s.aparelho = p.aparelho AND s.status = 'ativa')) AS renova_sozinho, SUM(EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho)) AS com_push {SOCIO}"))
add('com plano sem pagar (cortesia, presente)', q(f"SELECT COUNT(*) AS com_plano, SUM(aparelho IN (SELECT aparelho FROM cortesias)) AS cortesias, SUM(NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = planos.aparelho AND d.status = 'pago')) AS nunca_pagou FROM planos WHERE ate > {A} AND aparelho NOT LIKE 'teste-%'"))
add('vencimentos por dia, sem renovar sozinho', q(f"SELECT date((p.ate - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n {SOCIO} AND p.ate < {A + 14 * DIA} AND NOT EXISTS (SELECT 1 FROM assinaturas s WHERE s.aparelho = p.aparelho AND s.status = 'ativa') GROUP BY dia ORDER BY dia"))
add('pagos por produto (14 dias)', q(f"SELECT produto, COUNT(*) AS n, ROUND(SUM(valor), 2) AS soma FROM pedidos WHERE status = 'pago' AND pago_em > {A - 14 * DIA} GROUP BY produto ORDER BY n DESC"))
add('pagos por dia (14 dias)', q(f"SELECT date((pago_em - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n, ROUND(SUM(valor), 2) AS soma FROM pedidos WHERE status = 'pago' AND pago_em > {A - 14 * DIA} GROUP BY dia ORDER BY dia"))
add('presentes do dono: viraram pagantes?', q("SELECT tipo, COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = 'pago' AND d.pago_em > g.em)) AS pagaram_depois FROM presentes_dono g WHERE tirado IS NULL GROUP BY tipo"))
add('passe curto: pagaram de novo?', q("SELECT produto, COUNT(DISTINCT aparelho) AS n, COUNT(DISTINCT CASE WHEN EXISTS (SELECT 1 FROM pedidos e WHERE e.aparelho = d.aparelho AND e.status = 'pago' AND e.pago_em > d.pago_em) THEN aparelho END) AS de_novo FROM pedidos d WHERE status = 'pago' AND produto IN ('aps', 'aps15', 'ap7', 'ap15') GROUP BY produto"))
add('convites (30 dias)', q(f"SELECT COUNT(*) AS n, SUM(socio_anfitriao) AS de_socio FROM convites WHERE em > {A - 30 * DIA}"))
add('bloqueados', q("SELECT COUNT(*) AS n FROM bloqueios"))
add('numeros da carteira', q("SELECT COUNT(*) AS n, MAX(numero) AS maior FROM socio_numeros"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
