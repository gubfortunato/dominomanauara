# numeros do mes e virada do ano. So SELECT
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
z('ap_dia', "SELECT substr(dia,1,7) AS mes, ROUND(AVG(n),1) AS media, COUNT(*) AS dias, MIN(dia) AS de, MAX(dia) AS ate FROM (SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora GROUP BY dia) GROUP BY mes")
z('ap_mes', "SELECT substr(dia,1,7) AS mes, COUNT(DISTINCT aparelho) AS n FROM acessos_hora GROUP BY mes")
z('ap_janelas', "SELECT (SELECT COUNT(DISTINCT aparelho) FROM acessos_hora WHERE dia BETWEEN '2026-12-02' AND '2026-12-31') AS d30, (SELECT ROUND(AVG(n),1) FROM (SELECT COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia BETWEEN '2026-12-23' AND '2026-12-29' GROUP BY dia)) AS s2329, (SELECT ROUND(AVG(n),1) FROM (SELECT COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia BETWEEN '2026-12-25' AND '2026-12-31' GROUP BY dia)) AS s2531")
z('dias', "SELECT a.dia, COUNT(DISTINCT a.aparelho) AS ap, (SELECT partidas FROM vivo_dia v WHERE v.dia = a.dia) AS partidas FROM acessos_hora a WHERE a.dia >= '2026-12-01' GROUP BY a.dia ORDER BY a.dia")
z('partidas', "SELECT substr(dia,1,7) AS mes, ROUND(AVG(partidas),1) AS media, SUM(partidas) AS total, COUNT(*) AS dias, MIN(dia) AS de FROM vivo_dia WHERE dia < '2027-01-01' GROUP BY mes")
z('partidas_s', "SELECT (SELECT ROUND(AVG(partidas),1) FROM vivo_dia WHERE dia BETWEEN '2026-12-23' AND '2026-12-29') AS s2329, (SELECT ROUND(AVG(partidas),1) FROM vivo_dia WHERE dia BETWEEN '2026-12-25' AND '2026-12-31') AS s2531")
z('nps', "SELECT COUNT(*) AS n, SUM(nota >= 9) AS prom, SUM(nota <= 6) AS det, ROUND(100.0 * (SUM(nota >= 9) - SUM(nota <= 6)) / COUNT(*), 1) AS nps FROM nps")
z('nps_dez', "SELECT COUNT(*) AS n, ROUND(100.0 * (SUM(nota >= 9) - SUM(nota <= 6)) / COUNT(*), 1) AS nps FROM nps WHERE criado < 1798776000000")
z('nps_novas', "SELECT nota, socio, versao, gatilho, q, " + "datetime((criado - 14400000)/1000,'unixepoch') AS quando FROM nps WHERE criado >= 1798776000000 ORDER BY criado")
z('nps_visto', "SELECT dia, SUM(n) AS n FROM nps_visto WHERE dia >= '2026-12-28' AND gatilho != 'mais' GROUP BY dia")
z('periodos', "SELECT periodo, COUNT(*) AS gente, MAX(pontos) AS maior, SUM(jogadas) AS jogadas FROM calcada WHERE periodo LIKE 'A20%' OR periodo LIKE 'M%' OR periodo >= 'S2026-12-14' GROUP BY periodo ORDER BY periodo")
z('top_a', "SELECT r.nome, r.pontos, r.jogadas, EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = r.aparelho AND p.ate > " + str(A) + ") AS socio FROM calcada r WHERE periodo = 'A2027' ORDER BY pontos DESC LIMIT 5")
z('top_dez', "SELECT r.nome, r.pontos, r.ganhas, r.jogadas, EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = r.aparelho AND p.ate > " + str(A) + ") AS socio FROM calcada r WHERE periodo = 'M2026-12' ORDER BY pontos DESC LIMIT 6")
z('top_ano', "SELECT MAX(nome) AS nome, SUM(pontos) AS pontos, EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = r.aparelho AND p.ate > " + str(A) + ") AS socio FROM calcada r WHERE periodo IN ('M2026-11','M2026-12') GROUP BY aparelho ORDER BY pontos DESC LIMIT 6")
z('campeoes', "SELECT tipo, periodo, nome, pontos, datetime((em - 14400000)/1000,'unixepoch') AS em FROM campeoes WHERE em >= 1798689600000 ORDER BY em")
z('avisos', "SELECT e.chave, COUNT(*) AS n, datetime((MIN(e.em) - 14400000)/1000,'unixepoch') AS de, datetime((MAX(e.em) - 14400000)/1000,'unixepoch') AS ate FROM avisos_ev e WHERE e.em >= 1798689600000 GROUP BY e.chave ORDER BY MIN(e.em)")
z('avisos_total', "SELECT COUNT(*) AS n FROM avisos")
z('saidas', "SELECT dia, k, n FROM tempo_uso WHERE k LIKE 'saiu%' ORDER BY dia, k")
z('falhas', "SELECT hora, rota, n, substr(erro,1,120) AS erro FROM falhas WHERE hora >= '2026-12-31T20' OR hora >= '2026-12-31 20' ORDER BY hora DESC LIMIT 20")
z('jogo_hora', "SELECT * FROM jogo_hora WHERE dia IN ('2026-12-24','2026-12-31') AND hora >= 17 OR dia IN ('2026-12-25','2027-01-01') AND hora <= 3 ORDER BY dia, hora")
z('pico', "SELECT dia, MAX(maximo) AS pico FROM pico_hora WHERE dia >= '2026-12-22' GROUP BY dia ORDER BY dia")
z('vendas', "SELECT date((pago_em - 14400000)/1000,'unixepoch') AS dia, produto, COUNT(*) AS n, ROUND(SUM(valor),2) AS v FROM pedidos WHERE status = 'pago' AND pago_em >= 1798603200000 AND " + FORA + " GROUP BY dia, produto ORDER BY dia")
j = cf2('https://api.gubfort.workers.dev/campeoes'); add('pub_campeoes', {k: j.get(k) for k in ('ano2026', 'atuais', 'erro')} if isinstance(j, dict) else j)
j = cf2('https://api.gubfort.workers.dev/ranking'); add('pub_ranking', {k: (v if not isinstance(v, (list, dict)) else str(v)[:700]) for k, v in j.items()} if isinstance(j, dict) else j)
j = cf2('https://api.gubfort.workers.dev/ranking/campeao'); add('pub_campeao', j)
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
