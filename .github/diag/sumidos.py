# 02/12 (só leitura; dono: "Sim" a descobrir por que pararam os que jogavam): quem tinha 5+ partidas e não abre o app há
# 7 dias ou mais ("sumiu"), comparado com quem tem 5+ partidas e abriu nos últimos 2 dias ("fica"). Só contagens.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== por que pararam os que jogavam (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
AG = "(strftime('%s','now') * 1000)"
D = 86400000
G = f"""WITH g AS (SELECT j.aparelho AS ap, j.ultimo AS ult, j.primeiro AS pri, j.partidas AS tot,
  CASE WHEN {AG} - j.ultimo >= 7 * {D} THEN 'sumiu' WHEN {AG} - j.ultimo < 3 * {D} THEN 'fica' END AS grupo
  FROM jogadores j WHERE j.jogou = 1 AND j.partidas >= 5 AND j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos))"""
def add(t, sql): L.append('== ' + t); L.append(json.dumps(q(sql), ensure_ascii=False))
# a janela de cada um: os 7 dias antes de sumir (sumiu) ou os últimos 7 dias (fica)
JAN = "date((g.ult - 4 * 3600000) / 1000, 'unixepoch')"
add('tamanho, sócio (já foi / plano valendo agora / plano acabou entre 3 dias antes e 1 dia depois do último dia), presente que acabou perto',
    f"""{G} SELECT grupo, COUNT(*) AS n,
      SUM(EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = g.ap)) AS ja_socio,
      SUM(EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = g.ap AND p.ate > {AG})) AS plano_valendo,
      SUM(EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = g.ap AND p.ate BETWEEN g.ult - 3 * {D} AND g.ult + {D})) AS plano_acabou_perto,
      SUM(EXISTS (SELECT 1 FROM presentes r WHERE r.aparelho = g.ap AND r.ate BETWEEN g.ult - 3 * {D} AND g.ult + {D})) AS presente_acabou_perto,
      SUM(EXISTS (SELECT 1 FROM cortesias c WHERE c.aparelho = g.ap)) AS cortesia
    FROM g WHERE grupo IS NOT NULL GROUP BY grupo""")
add('lembrete no celular ligado; recebeu o "sentimos sua falta" (7) ou o último (30)',
    f"""{G} SELECT grupo, COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM avisos a WHERE a.aparelho = g.ap)) AS com_lembrete,
      SUM(EXISTS (SELECT 1 FROM avisos a JOIN avisos_volta v ON v.id = a.id WHERE a.aparelho = g.ap AND v.fase = 7)) AS recebeu_7,
      SUM(EXISTS (SELECT 1 FROM avisos a JOIN avisos_volta v ON v.id = a.id WHERE a.aparelho = g.ap AND v.fase = 30)) AS recebeu_30
    FROM g WHERE grupo IS NOT NULL GROUP BY grupo""")
add('limite do dia (grátis: 5 na mesa rápida, 2 com os amigos): bateu no último dia / dias que bateu na janela de 7 dias',
    f"""{G} SELECT grupo, COUNT(*) AS n,
      SUM(EXISTS (SELECT 1 FROM limites l WHERE l.aparelho = g.ap AND l.dia = {JAN} AND (l.publicas >= 5 OR l.partidas >= 2))) AS bateu_no_ultimo_dia,
      SUM((SELECT COUNT(*) FROM limites l WHERE l.aparelho = g.ap AND l.dia BETWEEN date({JAN}, '-6 days') AND {JAN} AND (l.publicas >= 5 OR l.partidas >= 2)) >= 1) AS bateu_na_janela,
      SUM((SELECT COUNT(*) FROM limites l WHERE l.aparelho = g.ap AND l.dia BETWEEN date({JAN}, '-6 days') AND {JAN} AND (l.publicas >= 5 OR l.partidas >= 2)) >= 3) AS bateu_3_dias_ou_mais
    FROM g WHERE grupo IS NOT NULL GROUP BY grupo""")
add('onde jogava: online no ranking (calçada) / offline / os dois',
    f"""{G}, m AS (SELECT grupo, EXISTS (SELECT 1 FROM calcada c WHERE c.aparelho = g.ap) AS online, EXISTS (SELECT 1 FROM offline_uso o WHERE o.aparelho = g.ap) AS offline FROM g WHERE grupo IS NOT NULL)
    SELECT grupo, COUNT(*) AS n, SUM(online AND NOT offline) AS so_online, SUM(offline AND NOT online) AS so_offline, SUM(online AND offline) AS os_dois, SUM(NOT online AND NOT offline) AS nenhum FROM m GROUP BY grupo""")
add('aproveitamento online (semanas somadas, quem tem 10+ partidas online)',
    f"""{G}, w AS (SELECT grupo, (SELECT SUM(jogadas) FROM calcada c WHERE c.aparelho = g.ap AND c.periodo LIKE 'S%') AS jg, (SELECT SUM(ganhas) FROM calcada c WHERE c.aparelho = g.ap AND c.periodo LIKE 'S%') AS gn FROM g WHERE grupo IS NOT NULL)
    SELECT grupo, COUNT(*) AS n, SUM(1.0 * gn / jg < 0.4) AS menos_40, SUM(1.0 * gn / jg >= 0.4 AND 1.0 * gn / jg < 0.5) AS de_40_a_50, SUM(1.0 * gn / jg >= 0.5 AND 1.0 * gn / jg < 0.6) AS de_50_a_60, SUM(1.0 * gn / jg >= 0.6) AS de_60_mais FROM w WHERE jg >= 10 GROUP BY grupo""")
add('turma, menor de 18, bloqueado, abandonos de partida',
    f"""{G} SELECT grupo, COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM turma_membros t WHERE t.aparelho = g.ap)) AS em_turma,
      SUM(EXISTS (SELECT 1 FROM jogadores_nome x WHERE x.aparelho = g.ap AND x.menor = 1)) AS menor,
      SUM(EXISTS (SELECT 1 FROM bloqueios b WHERE b.aparelho = g.ap)) AS bloqueado,
      SUM(EXISTS (SELECT 1 FROM abandonos a WHERE a.aparelho = g.ap)) AS abandonou_partida
    FROM g WHERE grupo IS NOT NULL GROUP BY grupo""")
add('dias com partida terminada (desde que a contagem existe)',
    f"""{G}, d AS (SELECT grupo, (SELECT COUNT(*) FROM partidas_dia p WHERE p.aparelho = g.ap) AS dias FROM g WHERE grupo IS NOT NULL)
    SELECT grupo, COUNT(*) AS n, SUM(dias <= 1) AS um_dia, SUM(dias BETWEEN 2 AND 3) AS de_2_a_3, SUM(dias BETWEEN 4 AND 7) AS de_4_a_7, SUM(dias >= 8) AS oito_mais FROM d GROUP BY grupo""")
add('quanto tempo durou (do primeiro ao último dia), e partidas no total',
    f"""{G} SELECT grupo, COUNT(*) AS n, SUM(ult - pri < {D}) AS mesmo_dia, SUM(ult - pri >= {D} AND ult - pri < 7 * {D}) AS de_1_a_6_dias, SUM(ult - pri >= 7 * {D}) AS sete_mais,
      SUM(tot BETWEEN 5 AND 9) AS p5_9, SUM(tot BETWEEN 10 AND 29) AS p10_29, SUM(tot >= 30) AS p30_mais FROM g WHERE grupo IS NOT NULL GROUP BY grupo""")
add('sumiu: último dia que abriu o app (Manaus)',
    f"""{G} SELECT date((ult - 4 * 3600000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM g WHERE grupo = 'sumiu' GROUP BY dia ORDER BY dia""")
add('sumiu no mesmo dia da chegada com 5+ partidas: chegaram por dia',
    f"""{G} SELECT date((pri - 4 * 3600000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM g WHERE grupo = 'sumiu' AND ult - pri < {D} GROUP BY dia ORDER BY dia""")
open(OUT, 'a').write('\n'.join(L) + '\n')
