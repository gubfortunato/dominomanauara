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
SOC = """s AS (SELECT p.aparelho AS ap, MIN(d.pago_em) AS ini, MAX(d.pago_em) AS ultpg, CASE WHEN n.aparelho IS NOT NULL AND n.ate = p.ate THEN MAX(COALESCE(n.ate_antes, 0), p.desde) ELSE p.ate END AS fim, (n.aparelho IS NOT NULL AND n.ate = p.ate AND n.via <> 'passe') AS gift,
  EXISTS (SELECT 1 FROM assinaturas a WHERE a.aparelho = p.aparelho AND a.status = 'ativa') AS renova
  FROM planos p JOIN pedidos d ON d.aparelho = p.aparelho AND d.status = 'pago' LEFT JOIN natal_presente n ON n.aparelho = p.aparelho
  WHERE p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) GROUP BY p.aparelho)"""
DF = "date(fim/1000 - 14400, 'unixepoch')"
UP = "(SELECT d.produto FROM pedidos d WHERE d.aparelho = s.ap AND d.status = 'pago' ORDER BY d.pago_em DESC LIMIT 1)"
z('relatorios oficiais', "SELECT dia, json_extract(dados, '$.socios') AS socios, json_extract(dados, '$.novos') AS novos, json_extract(dados, '$.pessoas') AS pessoas FROM relatorios WHERE dia >= '2026-12-07' ORDER BY dia")
z('chaves do relatorio', "SELECT group_concat(k.key) AS ks FROM relatorios r, json_each(r.dados) k WHERE r.dia = '2026-12-24'")
z('acabaram por dia', "WITH " + SOC + " SELECT " + DF + " AS dia, COUNT(*) AS acabou, SUM(gift) AS ganhou_presente, SUM(renova) AS com_assinatura, SUM(EXISTS (SELECT 1 FROM acessos_hora a WHERE a.aparelho = s.ap AND a.dia >= '2026-12-23')) AS abriu_23a25 FROM s WHERE fim BETWEEN 1796529600000 AND " + str(A) + " GROUP BY 1 ORDER BY 1")
z('primeiro pagamento por dia', "WITH " + SOC + " SELECT date(ini/1000 - 14400, 'unixepoch') AS dia, COUNT(*) AS n FROM s WHERE ini >= 1796529600000 GROUP BY 1 ORDER BY 1")
z('pagou de novo por dia (renovou)', "WITH " + SOC + " SELECT date(d.pago_em/1000 - 14400, 'unixepoch') AS dia, COUNT(DISTINCT d.aparelho) AS n FROM pedidos d JOIN s ON s.ap = d.aparelho WHERE d.status = 'pago' AND d.pago_em > s.ini + 60000 AND d.pago_em >= 1796529600000 GROUP BY 1 ORDER BY 1")
z('acabaram 16 a 25/12: que plano era', "WITH " + SOC + " SELECT " + UP + " AS produto, COUNT(*) AS n, SUM(gift) AS ganhou_presente, SUM(EXISTS (SELECT 1 FROM acessos_hora a WHERE a.aparelho = s.ap AND a.dia >= '2026-12-23')) AS abriu_23a25 FROM s WHERE fim BETWEEN 1797393600000 AND " + str(A) + " GROUP BY 1 ORDER BY 2 DESC")
z('vao acabar ate 10/01, por dia', "WITH " + SOC + " SELECT " + DF + " AS dia, COUNT(*) AS n, SUM(renova) AS renova_sozinho, SUM(EXISTS (SELECT 1 FROM acessos_hora a WHERE a.aparelho = s.ap AND a.dia >= '2026-12-19')) AS abriu_7d FROM s WHERE fim > " + str(A) + " AND fim < 1799640000000 AND ini < " + str(A) + " GROUP BY 1 ORDER BY 1")
z('ja foram socios e estao com o presente', "WITH " + SOC + " SELECT COUNT(*) AS n, SUM(fim >= 1797393600000) AS acabou_desde_16 FROM s WHERE gift = 1")
# rodada 1798224326.3467112

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
