# 22/12: conferir as reguas do painel da auditoria das 21h (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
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

FD = "d.aparelho NOT LIKE 'teste-%' AND d.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
FIM = "(strftime('%s', d.dia) + 100800) * 1000"   # 24h de Manaus daquele dia
PAGO = "EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = d.aparelho AND x.status = 'pago' AND x.pago_em < " + FIM + ")"
SOC = "(" + PAGO + " OR EXISTS (SELECT 1 FROM cortesias c WHERE c.aparelho = d.aparelho))"
PRES = "EXISTS (SELECT 1 FROM natal_presente n WHERE n.aparelho = d.aparelho AND n.em < " + FIM + ")"
z('dia', f"SELECT d.dia, COUNT(*) AS ap, SUM(NOT {SOC}) AS nunca_pagou, SUM(NOT {SOC} AND {PRES}) AS com_presente, SUM(CASE WHEN NOT {SOC} THEN d.n ELSE 0 END) AS part_gratis, SUM(NOT {SOC} AND d.n BETWEEN 1 AND 5) AS g1_5, SUM(NOT {SOC} AND d.n BETWEEN 6 AND 10) AS g6_10, SUM(NOT {SOC} AND d.n > 10) AS g11, SUM({SOC}) AS ja_pagou, SUM(CASE WHEN {SOC} THEN d.n ELSE 0 END) AS part_pagou FROM partidas_dia d WHERE d.dia >= '2026-12-01' AND {FD} GROUP BY d.dia ORDER BY d.dia")
z('conhecidos', f"SELECT d.dia, SUM(NOT {SOC} AND j.primeiro < (strftime('%s', d.dia) + 14400) * 1000) AS gratis_conhecidos, SUM(NOT {SOC} AND j.primeiro >= (strftime('%s', d.dia) + 14400) * 1000) AS gratis_novos FROM partidas_dia d LEFT JOIN jogadores j ON j.aparelho = d.aparelho WHERE d.dia >= '2026-12-01' AND {FD} GROUP BY d.dia ORDER BY d.dia")
z('limites_rede_desde', "SELECT MIN(dia) de, MAX(dia) ate, COUNT(*) n FROM limites_rede")
z('bateram', "SELECT r.dia, r.tipo, COUNT(DISTINCT r.aparelho) n FROM limites_rede r WHERE r.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) GROUP BY r.dia, r.tipo ORDER BY r.dia")
for a, b in (('2026-12-01', '2026-12-07'), ('2026-12-08', '2026-12-14'), ('2026-12-16', '2026-12-22')):
    z('conv ' + a, f"WITH b AS (SELECT aparelho, MIN(em) em FROM limites_rede WHERE dia BETWEEN '{a}' AND '{b}' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) GROUP BY aparelho) SELECT COUNT(*) bateram, SUM(EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = b.aparelho AND x.status = 'pago' AND x.pago_em < b.em)) ja_tinha_pago, SUM(EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = b.aparelho AND x.status = 'pago' AND x.pago_em BETWEEN b.em AND b.em + 604800000)) pagou_7d, SUM(EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = b.aparelho AND x.status = 'pago' AND x.pago_em BETWEEN b.em AND b.em + 172800000)) pagou_2d FROM b")
    z('jog5 ' + a, f"WITH b AS (SELECT d.aparelho, MIN(d.dia) dia FROM partidas_dia d WHERE d.dia BETWEEN '{a}' AND '{b}' AND d.n >= 5 AND {FD} AND NOT {SOC} GROUP BY d.aparelho) SELECT COUNT(*) jogaram5, SUM(EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = b.aparelho AND x.status = 'pago' AND x.pago_em BETWEEN strftime('%s', b.dia) * 1000 AND strftime('%s', b.dia) * 1000 + 7 * 86400000)) pagou_7d FROM b")
z('vendas', "SELECT date((p.pago_em - 14400000) / 1000, 'unixepoch') dia, COUNT(*) n, ROUND(SUM(p.valor), 2) v, SUM(NOT EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = p.aparelho AND x.status = 'pago' AND x.pago_em < p.pago_em)) primeira, SUM(p.produto = 'ap1') passe15, SUM(p.produto IN ('apq','aps')) passe7 FROM pedidos p WHERE p.status = 'pago' AND p.pago_em >= 1796097600000 AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) GROUP BY dia ORDER BY dia")
z('produtos', "SELECT produto, valor, COUNT(*) n FROM pedidos WHERE status = 'pago' AND pago_em >= 1796097600000 GROUP BY produto, valor ORDER BY n DESC")
CONT = """COALESCE((SELECT publicas + partidas FROM limites l WHERE l.dia = d.dia AND l.aparelho = d.aparelho), 0) + COALESCE((SELECT n FROM offline_uso o WHERE o.dia = d.dia AND o.aparelho = d.aparelho), 0) + COALESCE((SELECT n FROM intervalo_uso i WHERE i.dia = d.dia AND i.aparelho = d.aparelho), 0)"""
z('fora', f"SELECT d.dia, COUNT(*) ap, SUM(d.n) feitas, SUM({CONT}) contadas, SUM(MAX(0, d.n - ({CONT}))) sem_contar, SUM(d.n - ({CONT}) >= 5) ap5, SUM(d.n - ({CONT}) >= 10) ap10 FROM partidas_dia d WHERE d.dia >= '2026-12-21' AND {FD} AND NOT {SOC} AND NOT {PRES} GROUP BY d.dia ORDER BY d.dia")
z('offline', "SELECT o.dia, COUNT(*) ap, SUM(o.n) n, SUM(o.n >= 3) tres FROM offline_uso o GROUP BY o.dia ORDER BY o.dia")

# rodada 1798550157.3281329
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
