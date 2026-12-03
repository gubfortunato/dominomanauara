# 02/12 (só leitura; dono: "esses números me preocupam", com print do painel Quem joga e quem sumiu): de onde vêm os
# sumidos. Só contagens: por faixa e partidas jogadas, por semana de chegada, os ativos por dia e o mesmo apelido em outro
# aparelho ativo (troca do Safari para o app instalado, ou de celular). Nenhum apelido nem código sai daqui.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== retenção (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
AG = "(strftime('%s','now') * 1000)"
D = 86400000
FORA = "j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
FAIXA = f"CASE WHEN {AG} - j.ultimo < 3 * {D} THEN '1 ativo' WHEN {AG} - j.ultimo < 7 * {D} THEN '2 esfriando' WHEN {AG} - j.ultimo < 30 * {D} THEN '3 sumido' ELSE '4 abandonou' END"
PART = "CASE WHEN j.partidas = 0 THEN 'a 0' WHEN j.partidas = 1 THEN 'b 1' WHEN j.partidas <= 4 THEN 'c 2-4' WHEN j.partidas <= 9 THEN 'd 5-9' WHEN j.partidas <= 29 THEN 'e 10-29' ELSE 'f 30+' END"
def add(t, sql): L.append('== ' + t); L.append(json.dumps(q(sql), ensure_ascii=False))
add('faixa x partidas terminadas (quem jogou alguma mão; semente = já existia antes da contagem)',
    f"SELECT {FAIXA} AS faixa, {PART} AS partidas, SUM(j.semente) AS semente, COUNT(*) AS n FROM jogadores j WHERE j.jogou = 1 AND {FORA} GROUP BY faixa, partidas ORDER BY faixa, partidas")
add('faixa x quanto tempo ficou (do primeiro ao último dia que abriu)',
    f"SELECT {FAIXA} AS faixa, CASE WHEN j.ultimo - j.primeiro < {D} THEN 'a mesmo dia' WHEN j.ultimo - j.primeiro < 7 * {D} THEN 'b 1-6 dias' WHEN j.ultimo - j.primeiro < 21 * {D} THEN 'c 7-20 dias' ELSE 'd 21+ dias' END AS ficou, COUNT(*) AS n FROM jogadores j WHERE j.jogou = 1 AND {FORA} GROUP BY faixa, ficou ORDER BY faixa, ficou")
add('por semana de chegada (Manaus): chegaram e jogaram, ativos (até 2 dias), até 6 dias, com 5+ e 20+ partidas',
    f"SELECT strftime('%Y-%m-%d', (j.primeiro - 4 * 3600000) / 1000, 'unixepoch', '-6 days', 'weekday 1') AS semana, COUNT(*) AS n, SUM({AG} - j.ultimo < 3 * {D}) AS ativos, SUM({AG} - j.ultimo < 7 * {D}) AS ate6, SUM(j.partidas >= 5) AS p5, SUM(j.partidas >= 20) AS p20, SUM(j.semente) AS semente FROM jogadores j WHERE j.jogou = 1 AND {FORA} GROUP BY semana ORDER BY semana")
add('sumidos e abandonaram com apelido: quantos têm o mesmo apelido num aparelho ativo nos últimos 7 dias (provável a mesma pessoa em outro aparelho; nomes comuns contam a mais)',
    f"SELECT faixa, COUNT(*) AS com_apelido, SUM(outro) AS mesmo_apelido_ativo FROM (SELECT {FAIXA} AS faixa, EXISTS (SELECT 1 FROM jogadores_nome n2 JOIN jogadores j2 ON j2.aparelho = n2.aparelho WHERE n2.nome = n.nome AND n2.aparelho != n.aparelho AND {AG} - j2.ultimo < 7 * {D}) AS outro FROM jogadores j JOIN jogadores_nome n ON n.aparelho = j.aparelho WHERE j.jogou = 1 AND {FORA} AND {AG} - j.ultimo >= 7 * {D}) GROUP BY faixa ORDER BY faixa")
add('sumidos de verdade (5+ partidas, 7+ dias sem abrir): quantos, quantos já foram sócios',
    f"SELECT {FAIXA} AS faixa, COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = j.aparelho)) AS ja_socio, SUM(j.partidas) AS partidas FROM jogadores j WHERE j.jogou = 1 AND j.partidas >= 5 AND {FORA} AND {AG} - j.ultimo >= 7 * {D} GROUP BY faixa ORDER BY faixa")
add('aparelhos que abriram o app por dia (Manaus, 40 dias)',
    "SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia >= date('now', '-4 hours', '-40 days') AND aparelho NOT LIKE 'teste-%' GROUP BY dia ORDER BY dia")
add('aparelhos que abriram o app por semana (Manaus, segunda a domingo)',
    "SELECT date(dia, '-6 days', 'weekday 1') AS semana, COUNT(DISTINCT dia) AS dias, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE aparelho NOT LIKE 'teste-%' GROUP BY semana ORDER BY semana")
add('quem terminou partida por dia (40 dias): pessoas e partidas',
    "SELECT dia, COUNT(*) AS jogadores, SUM(n) AS partidas FROM partidas_dia WHERE dia >= date('now', '-4 hours', '-40 days') AND aparelho NOT LIKE 'teste-%' GROUP BY dia ORDER BY dia")
add('chegaram por dia (40 dias): aparelhos novos, quantos jogaram alguma mão',
    f"SELECT date((j.primeiro - 4 * 3600000) / 1000, 'unixepoch') AS dia, COUNT(*) AS novos, SUM(j.jogou) AS jogaram FROM jogadores j WHERE j.semente = 0 AND {FORA} AND j.primeiro >= {AG} - 40 * {D} GROUP BY dia ORDER BY dia")
add('sócios com plano valendo agora (aparelhos)', f"SELECT COUNT(*) AS n FROM planos WHERE ate > {AG} AND aparelho NOT LIKE 'teste-%'")
open(OUT, 'a').write('\n'.join(L) + '\n')
