# 02/12 (só leitura): os documentos de análise pedem para subir os limites do grátis por causa da volta no dia seguinte. Confere
# com os dados: onde os novos param (antes da 1ª mão? no meio da 1ª partida?), quantas partidas os novos jogam no 1º dia, se
# quem joga mais volta mais e vira sócio, e quantos dos que não são sócios batem em cada limite por dia. Só contagens.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== funil e limites (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
D = "date((%s - 14400000) / 1000, 'unixepoch')"
NOVOS = f"""SELECT j.aparelho, j.jogou, j.maos, {D % 'j.primeiro'} AS d0, {D % 'j.ultimo'} AS du,
  COALESCE((SELECT n FROM partidas_dia p WHERE p.aparelho = j.aparelho AND p.dia = {D % 'j.primeiro'}), 0) AS p0,
  EXISTS (SELECT 1 FROM planos s WHERE s.aparelho = j.aparelho) AS socio
  FROM jogadores j WHERE j.semente = 0 AND j.primeiro >= (strftime('%s','now') - 30 * 86400) * 1000 AND j.primeiro < (strftime('%s','now') - 86400) * 1000"""
L.append('== novos (30 dias, com 1 dia completo): jogaram alguma mão x não')
L.append(json.dumps(q(f"SELECT jogou, COUNT(*) AS n, SUM(du > d0) AS voltaram, SUM(socio) AS socios FROM ({NOVOS}) GROUP BY jogou")))
L.append('== dos que jogaram: partidas inteiras (200 pontos) terminadas no 1º dia')
L.append(json.dumps(q(f"""SELECT CASE WHEN p0 = 0 THEN '0 (só mãos)' WHEN p0 = 1 THEN '1' WHEN p0 <= 4 THEN '2-4' WHEN p0 <= 9 THEN '5-9' ELSE '10+' END AS faixa,
  COUNT(*) AS n, SUM(du > d0) AS voltaram, SUM(socio) AS socios FROM ({NOVOS}) WHERE jogou = 1 GROUP BY faixa ORDER BY MIN(p0)""")))
L.append('== dos que jogaram e não terminaram nenhuma partida no 1º dia: mãos jogadas (total do aparelho)')
L.append(json.dumps(q(f"""SELECT CASE WHEN maos <= 1 THEN '1' WHEN maos <= 3 THEN '2-3' WHEN maos <= 6 THEN '4-6' ELSE '7+' END AS maos_f, COUNT(*) AS n, SUM(du > d0) AS voltaram
  FROM ({NOVOS}) WHERE jogou = 1 AND p0 = 0 GROUP BY maos_f ORDER BY MIN(maos)""")))
L.append('== últimos 7 dias, quem não é sócio: por dia, quantos jogaram, e quantos bateram em cada limite')
L.append(json.dumps(q("""SELECT d.dia, COUNT(*) AS jogaram,
  SUM(COALESCE(l.publicas, 0) >= 5) AS rapida_5, SUM(COALESCE(l.partidas, 0) >= 2) AS amigos_2, SUM(COALESCE(o.n, 0) >= 5) AS offline_5,
  SUM(COALESCE(l.publicas, 0) >= 5 OR COALESCE(l.partidas, 0) >= 2 OR COALESCE(o.n, 0) >= 5) AS algum_limite
  FROM partidas_dia d LEFT JOIN limites l ON l.dia = d.dia AND l.aparelho = d.aparelho LEFT JOIN offline_uso o ON o.dia = d.dia AND o.aparelho = d.aparelho
  WHERE d.dia >= date('now', '-7 day') AND NOT EXISTS (SELECT 1 FROM planos s WHERE s.aparelho = d.aparelho AND s.ate > strftime('%s','now') * 1000)
  GROUP BY d.dia ORDER BY d.dia""")))
L.append('== últimos 7 dias, quem não é sócio: partidas por dia (por pessoa-dia)')
L.append(json.dumps(q("""SELECT CASE WHEN n = 1 THEN '1' WHEN n <= 4 THEN '2-4' WHEN n <= 9 THEN '5-9' WHEN n <= 14 THEN '10-14' ELSE '15+' END AS faixa, COUNT(*) AS pessoa_dias
  FROM partidas_dia d WHERE dia >= date('now', '-7 day') AND NOT EXISTS (SELECT 1 FROM planos s WHERE s.aparelho = d.aparelho AND s.ate > strftime('%s','now') * 1000)
  GROUP BY faixa ORDER BY MIN(n)""")))
L.append('== vendas por semana (pedidos pagos, valor) — últimas 5 semanas')
L.append(json.dumps(q("""SELECT strftime('%Y-%W', (pago_em - 14400000) / 1000, 'unixepoch') AS semana, COUNT(*) AS n, ROUND(SUM(valor), 2) AS valor,
  SUM(produto LIKE 'ap%') AS planos FROM pedidos WHERE status = 'pago' AND pago_em >= (strftime('%s','now') - 35 * 86400) * 1000 GROUP BY semana ORDER BY semana""")))
open(OUT, 'a').write('\n'.join(L) + '\n')
