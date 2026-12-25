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
# 23/12 (pedido do dono): impulsionamento do Reels, 23 a 27/12. Só SELECT, só totais por dia
INI = 1797393600000   # 16/12/2026 0h em Manaus
D = "date((j.primeiro - 14400000) / 1000, 'unixepoch')"
JN = f"j.primeiro >= {INI} AND j.semente = 0 AND " + "j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT da.aparelho FROM dono_aparelhos da)"
JS = "EXISTS (SELECT 1 FROM planos pl WHERE pl.aparelho = j.aparelho AND pl.desde < j.primeiro - 600000)"   # sócio antigo que só trocou de aparelho
import os, urllib.request as _u, urllib.error as _e
ACC = os.environ.get('CLOUDFLARE_ACCOUNT_ID'); TK = os.environ.get('CLOUDFLARE_API_TOKEN')
def cf(url, corpo=None):
    try: return json.loads(_u.urlopen(_u.Request('https://api.cloudflare.com/client/v4' + url, data=json.dumps(corpo).encode() if corpo else None, headers={'Authorization': 'Bearer ' + TK, 'Content-Type': 'application/json'}), timeout=60).read())
    except _e.HTTPError as x: return {'erro': str(x.code) + ' ' + x.read().decode()[:400]}
    except Exception as x: return {'erro': repr(x)[:200]}
def cf2(u):
    try: return json.loads(_u.urlopen(_u.Request(u, headers={'User-Agent': 'diag', 'Origin': 'https://dominomanauara.com.br'}), timeout=30).read())
    except Exception as x: return {'erro': repr(x)[:200]}
ag = int(time.time() * 1000)
def tel(nome, filtros, grupos, dias=7, lim=200, ini=None, fim=None):
    q = {'queryId': 'aud', 'view': 'calculations', 'limit': lim, 'timeframe': {'from': ini or ag - int(dias * 86400000), 'to': fim or ag}, 'parameters': {'datasets': ['cloudflare-workers'], 'filters': filtros, 'calculations': [{'operator': 'count'}], 'limit': lim, 'groupBys': [{'type': g[1] if isinstance(g, tuple) else 'string', 'value': g[0] if isinstance(g, tuple) else g} for g in grupos]}}
    r = cf('/accounts/%s/workers/observability/telemetry/query' % ACC, q)
    try:
        ls = []
        for c in r['result']['calculations']:
            for a in c.get('aggregates') or []: ls.append([a.get('count', a.get('value'))] + [str(g.get('value'))[:170] for g in a.get('groups') or []])
        ls.sort(key=lambda x: -(x[0] or 0)); add(nome, [json.dumps(x, ensure_ascii=False) for x in ls[:lim]])
    except Exception as e: add(nome, [repr(e)[:100], str(r)[:500]])
    time.sleep(1)
F = lambda k, o, v, t='number': {'key': k, 'operation': o, 'type': t, 'value': v}
ST = '$workers.event.response.status'; TG = '$metadata.trigger'
H = 3600000; d24 = 1798084800000; DD = 86400000; WT = '$workers.wallTimeMs'
def quant(nome, filtros, grupos, ini, fim, lim=60, ordena=1):
    q = {'queryId': 'aud', 'view': 'calculations', 'limit': lim, 'timeframe': {'from': ini, 'to': fim}, 'parameters': {'datasets': ['cloudflare-workers'], 'filters': filtros, 'calculations': [{'operator': 'count'}, {'operator': 'median', 'key': WT, 'keyType': 'number'}, {'operator': 'p90', 'key': WT, 'keyType': 'number'}, {'operator': 'p99', 'key': WT, 'keyType': 'number'}], 'limit': lim, 'groupBys': [{'type': 'string', 'value': g} for g in grupos]}}
    r = cf('/accounts/%s/workers/observability/telemetry/query' % ACC, q); d = {}
    try:
        for c in r['result']['calculations']:
            for a in c.get('aggregates') or []: d.setdefault(' '.join(str(g.get('value')) for g in a.get('groups') or []), {})[c.get('calculation') or c.get('operator') or c.get('alias') or '?'] = round(a.get('value') or 0)
        add(nome, [json.dumps([k, v]) for k, v in sorted(d.items(), key=lambda x: -max([y for y in x[1].values()] or [0]))[:lim]])
    except Exception as e: add(nome, [repr(e)[:100], str(r)[:700]])
    time.sleep(1)
EV = F('$workers.eventType', 'eq', 'fetch', 'string'); EN = F('$metadata.type', 'eq', 'cf-worker-event', 'string')
C0 = 1798217671000   # 3.64.35 no ar
ENT = '$workers.entrypoint'; CL = '$workers.event.request.cf.colo'
SOC = """s AS (SELECT p.aparelho AS ap, MIN(d.pago_em) AS ini, CASE WHEN n.aparelho IS NOT NULL AND n.ate = p.ate THEN MAX(COALESCE(n.ate_antes, 0), p.desde) ELSE p.ate END AS fim
  FROM planos p JOIN pedidos d ON d.aparelho = p.aparelho AND d.status = 'pago' LEFT JOIN natal_presente n ON n.aparelho = p.aparelho
  WHERE p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) GROUP BY p.aparelho)"""
DIAS = "dd(t0) AS (SELECT 1795838400000 UNION ALL SELECT t0 + 86400000 FROM dd WHERE t0 < 1798171200000), dias AS (SELECT t0, date(t0/1000 - 14400, 'unixepoch') AS dia FROM dd)"
BASE = "v AS (SELECT dias.dia, s.ap FROM dias JOIN s ON s.ini < dias.t0 + 86400000 AND s.fim > dias.t0)"
AC = "ac AS (SELECT dia, aparelho, MIN(hora) AS h0, COUNT(*) AS nh FROM acessos_hora WHERE dia >= '2026-11-28' GROUP BY 1, 2)"
z('socios por dia', "WITH RECURSIVE " + DIAS + ", " + SOC + ", " + BASE + ", " + AC + " SELECT v.dia, COUNT(*) AS socios, COUNT(ac.aparelho) AS abriu, SUM(ac.h0 < 14) AS ate14, SUM(ac.nh) AS horas, COUNT(pd.aparelho) AS jogou, SUM(pd.n) AS partidas FROM v LEFT JOIN ac ON ac.dia = v.dia AND ac.aparelho = v.ap LEFT JOIN partidas_dia pd ON pd.dia = v.dia AND pd.aparelho = v.ap GROUP BY 1 ORDER BY 1")
z('painel fixo: pagou antes de 08/12 e vale ate depois de hoje', "WITH RECURSIVE " + DIAS + ", " + SOC + ", " + AC + ", f AS (SELECT ap FROM s WHERE ini < 1796702400000 AND fim > 1798257600000) SELECT dias.dia, (SELECT COUNT(*) FROM f) AS painel, COUNT(ac.aparelho) AS abriu, SUM(ac.h0 < 14) AS ate14, COUNT(pd.aparelho) AS jogou, SUM(pd.n) AS partidas FROM dias CROSS JOIN f LEFT JOIN ac ON ac.dia = dias.dia AND ac.aparelho = f.ap LEFT JOIN partidas_dia pd ON pd.dia = dias.dia AND pd.aparelho = f.ap GROUP BY 1 ORDER BY 1")
z('todos os aparelhos por dia', "WITH ac AS (SELECT dia, aparelho, MIN(hora) AS h0 FROM acessos_hora WHERE dia >= '2026-11-28' AND aparelho NOT LIKE 'teste-%' GROUP BY 1, 2) SELECT dia, COUNT(*) AS abriu, SUM(h0 < 14) AS ate14 FROM ac GROUP BY 1 ORDER BY 1")
z('todos: jogaram', "SELECT dia, COUNT(*) AS jogou, SUM(n) AS partidas FROM partidas_dia WHERE dia >= '2026-11-28' AND aparelho NOT LIKE 'teste-%' GROUP BY 1 ORDER BY 1")
z('hoje, socios de agora: ultimo dia que abriu', "WITH " + SOC + " SELECT COALESCE((SELECT MAX(dia) FROM acessos_hora a WHERE a.aparelho = s.ap), 'nunca/antes') AS ultimo, COUNT(*) AS n FROM s WHERE s.fim > " + str(A) + " AND s.ini < " + str(A) + " GROUP BY 1 ORDER BY 1 DESC")
z('abriu em algum dia da janela de 3 dias', "WITH " + SOC + ", j(k, a, b, t0, t1) AS (VALUES ('02-04/12','2026-12-02','2026-12-04',1796184000000,1796443200000),('09-11/12','2026-12-09','2026-12-11',1796788800000,1797048000000),('16-18/12','2026-12-16','2026-12-18',1797393600000,1797652800000),('20-22/12','2026-12-20','2026-12-22',1797739200000,1797998400000),('23-25/12','2026-12-23','2026-12-25',1797998400000,1798257600000)) SELECT j.k, COUNT(*) AS socios, SUM(EXISTS (SELECT 1 FROM acessos_hora a WHERE a.aparelho = s.ap AND a.dia BETWEEN j.a AND j.b)) AS abriu FROM j JOIN s ON s.ini < j.t0 AND s.fim > j.t1 - 86400000 GROUP BY 1 ORDER BY 1")
# rodada 1798224223.0573273

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
