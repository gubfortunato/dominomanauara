# 25/12 (pedido do dono: "entender por que parou de crescer"). Só SELECT. Cada aparelho vira um número sorteado pela ordem da tabela; sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    for k in range(3):
        r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
        try: return json.loads(r.stdout)[0]['results']
        except Exception: e = (r.stderr or r.stdout or '')[-300:]; time.sleep(6)
    return [{'erro': e}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
def z(t, sql): add(t, q(sql)); time.sleep(3)
# rodada 1798235174
D = lambda c: f"CAST((({c}) - 14400000) / 86400000 AS INTEGER)"   # dia de Manaus em número
DT = lambda c: f"CAST(julianday({c}) - 2440587.5 AS INTEGER)"     # 'AAAA-MM-DD' em número
F = "j.aparelho NOT LIKE 'teste-%'"
for k in range(6):
    z(f'jog{k}', f"""SELECT j.rowid AS r, CAST(j.primeiro / 60000 AS INTEGER) AS p, CAST(j.ultimo / 60000 AS INTEGER) AS u, j.partidas AS pt, j.maos AS m, j.jogou AS jg, j.semente AS s,
      (SELECT CASE WHEN n.menor = 1 THEN 2 WHEN n.nome IS NULL THEN 0 ELSE 1 END FROM jogadores_nome n WHERE n.aparelho = j.aparelho) AS nm,
      EXISTS (SELECT 1 FROM dono_aparelhos da WHERE da.aparelho = j.aparelho) AS dn,
      EXISTS (SELECT 1 FROM planos pl WHERE pl.aparelho = j.aparelho AND pl.desde < j.primeiro - 600000) AS js
      FROM jogadores j WHERE {F} AND j.rowid % 6 = {k}""")
for a in range(0, 60, 6):
    z(f'ac{a}', f"""SELECT {DT('x.dia')} AS d, group_concat(x.r) AS x FROM (SELECT DISTINCT a.dia, j.rowid AS r FROM acessos_hora a JOIN jogadores j ON j.aparelho = a.aparelho
      WHERE a.dia >= date('2026-10-26', '+{a} day') AND a.dia < date('2026-10-26', '+{a + 6} day') AND {F}) x GROUP BY x.dia""")
    z(f'pd{a}', f"""SELECT {DT('p.dia')} AS d, group_concat(j.rowid || ':' || p.n) AS x FROM partidas_dia p JOIN jogadores j ON j.aparelho = p.aparelho
      WHERE p.dia >= date('2026-10-26', '+{a} day') AND p.dia < date('2026-10-26', '+{a + 6} day') AND {F} GROUP BY p.dia""")
z('ped', """SELECT dense_rank() OVER (ORDER BY pg.pessoa) * (pg.pessoa IS NOT NULL) AS ps, j.rowid AS r, p.produto AS k, p.valor AS v, CAST(p.criado_em / 60000 AS INTEGER) AS c, CAST(p.pago_em / 60000 AS INTEGER) AS g, p.status AS st, pl.rowid AS pl,
   EXISTS (SELECT 1 FROM dono_aparelhos da WHERE da.aparelho = p.aparelho) AS dn FROM pedidos p LEFT JOIN jogadores j ON j.aparelho = p.aparelho LEFT JOIN planos pl ON pl.aparelho = p.aparelho LEFT JOIN pagadores pg ON pg.pedido = p.id WHERE p.aparelho NOT LIKE 'teste-%' AND p.status = 'pago'""")
z('planos', """SELECT pl.rowid AS pl, j.rowid AS r, CAST(pl.desde / 60000 AS INTEGER) AS de, CAST(pl.ate / 60000 AS INTEGER) AS ate, EXISTS (SELECT 1 FROM cortesias c WHERE c.aparelho = pl.aparelho) AS co, EXISTS (SELECT 1 FROM dono_aparelhos da WHERE da.aparelho = pl.aparelho) AS dn,
   (SELECT CAST(n.em / 60000 AS INTEGER) FROM natal_presente n WHERE n.aparelho = pl.aparelho) AS nem, (SELECT CAST(n.ate_antes / 60000 AS INTEGER) FROM natal_presente n WHERE n.aparelho = pl.aparelho) AS nan, (SELECT n.via FROM natal_presente n WHERE n.aparelho = pl.aparelho) AS nv,
   (SELECT CAST(MAX(g.em) / 60000 AS INTEGER) FROM presentes_dono g WHERE g.aparelho = pl.aparelho AND g.tirado IS NULL) AS gem, EXISTS (SELECT 1 FROM presentes f WHERE f.aparelho = pl.aparelho AND f.tipo = 'fundador') AS fu FROM planos pl LEFT JOIN jogadores j ON j.aparelho = pl.aparelho WHERE pl.aparelho NOT LIKE 'teste-%'""")
z('assin', "SELECT produto AS k, status AS st, CAST(criado_em / 60000 AS INTEGER) AS c, CAST(pago_em / 60000 AS INTEGER) AS g, CAST(cancelada_em / 60000 AS INTEGER) AS x, pagos AS n FROM assinaturas WHERE pago_em IS NOT NULL")
z('conv', "SELECT j.rowid AS r, CAST(c.em / 60000 AS INTEGER) AS em, c.socio_anfitriao AS so, c.quarta AS qu, dense_rank() OVER (ORDER BY c.anfitriao) AS an FROM convites c LEFT JOIN jogadores j ON j.aparelho = c.aparelho")
z('natalconv', "SELECT date((em - 14400000) / 1000, 'unixepoch') AS dia, via, COUNT(*) AS n, COUNT(DISTINCT padrinho) AS pad FROM natal_presente GROUP BY dia, via")
z('natallink', "SELECT date((em - 14400000) / 1000, 'unixepoch') AS dia, tipo, COUNT(*) AS n FROM natal_convite GROUP BY dia, tipo")
z('turma', "SELECT j.rowid AS r, CAST(t.entrou / 60000 AS INTEGER) AS em FROM turma_membros t JOIN jogadores j ON j.aparelho = t.aparelho")
z('funil', "SELECT dia, passo, modo, n FROM funil_uso ORDER BY dia, passo, modo")
z('lim', f"SELECT {DT('l.dia')} AS d, j.rowid AS r, l.mesas AS ms, l.partidas AS am, l.publicas AS ra FROM limites l JOIN jogadores j ON j.aparelho = l.aparelho WHERE {F}")
z('off', f"SELECT {DT('l.dia')} AS d, j.rowid AS r, l.n AS n FROM offline_uso l JOIN jogadores j ON j.aparelho = l.aparelho WHERE {F}")
z('inter', f"SELECT {DT('l.dia')} AS d, j.rowid AS r, l.n AS n FROM intervalo_uso l JOIN jogadores j ON j.aparelho = l.aparelho WHERE {F}")
z('guarda', "SELECT (SELECT MIN(dia) FROM limites) AS lim, (SELECT MIN(dia) FROM offline_uso) AS off, (SELECT MIN(dia) FROM intervalo_uso) AS inter, (SELECT MIN(dia) FROM acessos_hora) AS ac, (SELECT MIN(dia) FROM partidas_dia) AS pd, (SELECT MIN(dia) FROM funil_uso) AS fu, (SELECT MIN(em) FROM convites) AS cv, (SELECT MIN(primeiro) FROM jogadores WHERE semente = 0) AS jo, (SELECT MIN(dia) FROM burlas) AS bu, (SELECT MIN(em) FROM jogadores_nome) AS nm")
z('online1', "SELECT date((desde - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM aparelhos WHERE desde > 0 AND aparelho NOT LIKE 'teste-%' AND desde < 1794100000000 GROUP BY dia")
z('rel', "SELECT dia, json_extract(dados, '$.pessoas') AS pes, json_extract(dados, '$.novos') AS nov, json_extract(dados, '$.socios') AS soc, json_extract(dados, '$.acabaram') AS aca, json_extract(dados, '$.vendas.n') AS ven, json_extract(dados, '$.vendas.total') AS vto, json_extract(dados, '$.convites') AS cv, json_extract(dados, '$.fraude.burlas') AS bur, json_extract(dados, '$.fraude.bloqueios') AS blo, json_extract(dados, '$.v') AS v FROM relatorios ORDER BY dia")
z('vivo', "SELECT dia, partidas FROM vivo_dia ORDER BY dia")
z('burlas', "SELECT dia, tipo, via, COUNT(DISTINCT aparelho) AS n FROM burlas GROUP BY dia, tipo, via")
# novo que usa o mesmo apelido de um aparelho mais antigo: pista de quem apagou os dados ou trocou de aparelho (nao e prova)
z('repete', """WITH n AS (SELECT j.rowid AS r, j.primeiro AS p, lower(trim(x.nome)) AS nome FROM jogadores j JOIN jogadores_nome x ON x.aparelho = j.aparelho WHERE x.nome IS NOT NULL AND j.aparelho NOT LIKE 'teste-%'),
 m AS (SELECT nome, MIN(p) AS mp, COUNT(*) AS c FROM n GROUP BY nome) SELECT n.r AS r FROM n JOIN m ON m.nome = n.nome WHERE n.p > m.mp AND m.c > 1""")
z('avisos', "SELECT CASE WHEN endpoint LIKE '%apple%' THEN 'iphone' ELSE 'outros' END AS tp, COUNT(*) AS n FROM avisos GROUP BY tp")
z('npsq', "SELECT q FROM nps WHERE q IS NOT NULL LIMIT 3")
add('hora', [int(time.time() / 60)])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
