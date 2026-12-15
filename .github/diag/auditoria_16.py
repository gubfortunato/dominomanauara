# 15/12 (dono: "auditoria em busca de burlas, fraudes e portas abertas; muitos jogadores sem plano jogando e não convertendo").
# Só SELECT, só totais (nenhum nome, código ou aparelho sai). Sai criptografado.
import json, subprocess, sys
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
D0 = '2026-12-08'
FORA = "d.aparelho NOT LIKE 'teste-%' AND d.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
SOC = "(EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = d.aparelho) OR EXISTS (SELECT 1 FROM cortesias c WHERE c.aparelho = d.aparelho))"
add('1 jogadores e partidas por dia (gratis = nunca teve plano nem cortesia)', q(f"""SELECT d.dia, SUM(NOT {SOC}) AS gratis, SUM(CASE WHEN NOT {SOC} THEN d.n ELSE 0 END) AS part_gratis,
  SUM(NOT {SOC} AND d.n BETWEEN 1 AND 5) AS g1_5, SUM(NOT {SOC} AND d.n BETWEEN 6 AND 10) AS g6_10, SUM(NOT {SOC} AND d.n BETWEEN 11 AND 20) AS g11_20, SUM(NOT {SOC} AND d.n > 20) AS g21,
  SUM({SOC}) AS socios, SUM(CASE WHEN {SOC} THEN d.n ELSE 0 END) AS part_socios
  FROM partidas_dia d WHERE d.dia >= '{D0}' AND {FORA} GROUP BY d.dia ORDER BY d.dia"""))
CONT = """COALESCE((SELECT publicas + partidas FROM limites l WHERE l.dia = d.dia AND l.aparelho = d.aparelho), 0)
  + COALESCE((SELECT n FROM offline_uso o WHERE o.dia = d.dia AND o.aparelho = d.aparelho), 0)
  + COALESCE((SELECT n FROM intervalo_uso i WHERE i.dia = d.dia AND i.aparelho = d.aparelho), 0)"""
add('2 gratis: partidas contadas no limite x feitas', q(f"""SELECT d.dia, COUNT(*) AS aparelhos, SUM(d.n) AS feitas, SUM({CONT}) AS contadas,
  SUM(MAX(0, d.n - ({CONT}))) AS sem_contar, SUM(d.n - ({CONT}) >= 5) AS ap_5mais_sem_contar, SUM(d.n - ({CONT}) >= 10) AS ap_10mais_sem_contar
  FROM partidas_dia d WHERE d.dia >= '{D0}' AND {FORA} AND NOT {SOC} GROUP BY d.dia ORDER BY d.dia"""))
add('3 gratis: os 25 dias-aparelho com mais partidas (sem identificação)', q(f"""SELECT d.dia, strftime('%w', d.dia) AS dsem, d.n AS feitas,
  (SELECT publicas FROM limites l WHERE l.dia = d.dia AND l.aparelho = d.aparelho) AS rapidas, (SELECT partidas FROM limites l WHERE l.dia = d.dia AND l.aparelho = d.aparelho) AS amigos,
  (SELECT n FROM offline_uso o WHERE o.dia = d.dia AND o.aparelho = d.aparelho) AS offline, (SELECT n FROM intervalo_uso i WHERE i.dia = d.dia AND i.aparelho = d.aparelho) AS intervalo,
  (SELECT n FROM quarta_jog q WHERE q.dia = d.dia AND q.aparelho = d.aparelho) AS quarta, (SELECT n FROM desafio_uso x WHERE x.dia = d.dia AND x.aparelho = d.aparelho) AS desafio,
  (SELECT COUNT(DISTINCT aparelho) FROM pessoa_dia p2 WHERE p2.dia = d.dia AND p2.nome IN (SELECT nome FROM pessoa_dia p1 WHERE p1.dia = d.dia AND p1.aparelho = d.aparelho)) AS aparelhos_mesmo_apelido,
  (SELECT COUNT(DISTINCT nome) FROM pessoa_dia p3 WHERE p3.aparelho = d.aparelho AND p3.dia >= '{D0}') AS apelidos_no_aparelho,
  (d.aparelho IN (SELECT aparelho FROM aparelhos WHERE desde >= strftime('%s', d.dia) * 1000 + 3 * 3600000)) AS novo
  FROM partidas_dia d WHERE d.dia >= '{D0}' AND {FORA} AND NOT {SOC} ORDER BY d.n DESC LIMIT 25"""))
add('4 mesmo apelido em 2+ aparelhos gratis no dia', q(f"""SELECT dia, COUNT(*) AS apelidos, SUM(na >= 3) AS com3mais, SUM(na) AS aparelhos FROM (
  SELECT p.dia, p.nome, COUNT(DISTINCT p.aparelho) AS na FROM pessoa_dia p WHERE p.dia >= '{D0}' AND p.aparelho NOT IN (SELECT aparelho FROM planos) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)
  GROUP BY p.dia, p.nome HAVING na >= 2) GROUP BY dia ORDER BY dia"""))
add('5 rede com muitos apelidos diferentes no dia (3+ aparelhos gratis, 3+ apelidos)', q(f"""SELECT dia, COUNT(*) AS redes, SUM(na) AS aparelhos, MAX(na) AS max_aparelhos, MAX(nn) AS max_apelidos FROM (
  SELECT dia, marca, COUNT(DISTINCT aparelho) AS na, COUNT(DISTINCT nome) AS nn FROM pessoa_dia WHERE dia >= '{D0}' AND marca <> '' AND aparelho NOT IN (SELECT aparelho FROM planos)
  GROUP BY dia, marca HAVING na >= 3 AND nn >= 3) GROUP BY dia ORDER BY dia"""))
add('6 aparelhos novos gratis por dia e quantos jogaram 5+', q(f"""SELECT d.dia, COUNT(*) AS novos, SUM(d.n >= 5) AS jogaram5, SUM(d.n >= 10) AS jogaram10, SUM(d.n) AS partidas FROM partidas_dia d
  WHERE d.dia >= '{D0}' AND {FORA} AND NOT {SOC} AND d.aparelho IN (SELECT aparelho FROM aparelhos WHERE desde >= strftime('%s', d.dia) * 1000 + 3 * 3600000) GROUP BY d.dia ORDER BY d.dia"""))
add('7 burlas barradas por dia', q(f"SELECT dia, tipo, via, COUNT(*) AS n FROM burlas WHERE dia >= '{D0}' GROUP BY dia, tipo, via ORDER BY dia"))
add('8 bateram o limite (gratis) por dia e tipo', q(f"SELECT dia, tipo, COUNT(DISTINCT aparelho) AS aparelhos FROM limites_rede WHERE dia >= '{D0}' AND aparelho NOT IN (SELECT aparelho FROM planos) GROUP BY dia, tipo ORDER BY dia"))
add('9 conversao: quem bateu limite e depois pagou', q(f"""SELECT COUNT(DISTINCT r.aparelho) AS bateram, COUNT(DISTINCT CASE WHEN EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = r.aparelho AND x.status = 'pago' AND x.pago_em > r.em) THEN r.aparelho END) AS pagaram_depois
  FROM limites_rede r WHERE r.dia >= '2026-12-01'"""))
add('10 vendas por dia e produto', q("SELECT date((pago_em - 4 * 3600000) / 1000, 'unixepoch') AS dia, produto, COUNT(*) AS n, ROUND(SUM(valor), 2) AS valor FROM pedidos WHERE status = 'pago' AND pago_em >= strftime('%s', '2026-12-01') * 1000 GROUP BY dia, produto ORDER BY dia"))
add('11 aparelhos novos por dia (todos) e quantos viraram socio', q(f"""SELECT date((primeiro - 4 * 3600000) / 1000, 'unixepoch') AS dia, COUNT(*) AS novos, SUM(jogou) AS jogaram,
  SUM(EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = j.aparelho AND x.status = 'pago')) AS pagaram FROM jogadores j WHERE primeiro >= strftime('%s', '{D0}') * 1000 AND aparelho NOT LIKE 'teste-%' GROUP BY dia ORDER BY dia"""))
add('12 quarta dos amigos (livre na mesa de socio)', q("SELECT dia, COUNT(*) AS pessoas, SUM(n) AS partidas FROM quarta_jog GROUP BY dia ORDER BY dia DESC LIMIT 4"))
add('13 trazer plano / plano irmao (tentativas por dia)', q("SELECT date((criado_em - 4 * 3600000) / 1000, 'unixepoch') AS dia, tipo, COUNT(*) AS n FROM tentativas WHERE criado_em >= strftime('%s', '2026-12-01') * 1000 GROUP BY dia, tipo ORDER BY dia"))
add('14 planos ativos, cortesias e presentes', q("SELECT (SELECT COUNT(*) FROM planos WHERE ate > strftime('%s','now') * 1000) AS planos_ativos, (SELECT COUNT(*) FROM cortesias) AS cortesias, (SELECT COUNT(*) FROM presentes WHERE ate > strftime('%s','now') * 1000) AS presentes_ativos, (SELECT COUNT(*) FROM planos p WHERE ate > strftime('%s','now') * 1000 AND NOT EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = p.aparelho AND x.status = 'pago')) AS planos_sem_pedido_pago"))
add('15 meio livre usado por dia', q(f"SELECT dia, COUNT(*) AS aparelhos FROM meio_uso WHERE dia >= '{D0}' GROUP BY dia ORDER BY dia"))
open(OUT, 'a').write('\n'.join(L) + '\n')
