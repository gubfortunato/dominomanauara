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
# 25/12: quantos abrem o pagamento e nao pagam (so SELECT, so totais)
FP = "p.aparelho IS NOT NULL AND p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
ANT = "EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = p.aparelho AND x.status = 'pago' AND x.pago_em < p.criado_em)"
P1 = "EXISTS (SELECT 1 FROM pedidos y WHERE y.aparelho = p.aparelho AND y.status = 'pago' AND y.pago_em >= p.criado_em AND y.pago_em < p.criado_em + 86400000)"
PS = "EXISTS (SELECT 1 FROM pedidos y WHERE y.aparelho = p.aparelho AND y.status = 'pago' AND y.pago_em >= p.criado_em)"
for nome, ini in (('desde 05/11', 1793851200000), ('desde 07/12', 1796616000000)):
    z('abriu ' + nome, f"SELECT renova, COUNT(*) AS aparelhos, SUM(p1) AS pagou_24h, SUM(ps) AS pagou_depois, SUM(n) AS pedidos FROM (SELECT p.aparelho, {ANT} AS renova, MAX({P1}) AS p1, MAX({PS}) AS ps, COUNT(*) AS n FROM pedidos p WHERE {FP} AND p.criado_em >= {ini} AND p.criado_em < {A} - 3600000 GROUP BY p.aparelho, renova) GROUP BY renova")
    z('por produto ' + nome, f"SELECT p.produto, {ANT} AS renova, COUNT(*) AS n, SUM(p.status = 'pago') AS pagos FROM pedidos p WHERE {FP} AND p.criado_em >= {ini} AND p.criado_em < {A} - 3600000 GROUP BY p.produto, renova")
z('tempo ate pagar', f"SELECT {ANT} AS renova, COUNT(*) AS n, AVG(p.pago_em - p.criado_em) / 1000 AS media_s, SUM(p.pago_em - p.criado_em < 120000) AS ate2min, SUM(p.pago_em - p.criado_em BETWEEN 120000 AND 300000) AS de2a5, SUM(p.pago_em - p.criado_em > 300000) AS mais5 FROM pedidos p WHERE {FP} AND p.status = 'pago' AND p.produto IN ('ap1', 'aps', 'apq', 'ap3u', 'ap12u') GROUP BY renova")
z('socios com aviso ligado', f"SELECT COUNT(*) AS socios, SUM(EXISTS (SELECT 1 FROM avisos_id i JOIN avisos v ON v.endpoint = i.endpoint WHERE i.aparelho = l.aparelho)) AS com_aviso FROM planos l WHERE l.ate > {A} AND l.ate < {A} + 45 * 86400000 AND l.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND EXISTS (SELECT 1 FROM pedidos p WHERE p.aparelho = l.aparelho AND p.status = 'pago') AND NOT EXISTS (SELECT 1 FROM natal_presente np WHERE np.aparelho = l.aparelho AND np.ate = l.ate)")
z('cliente guardado', "SELECT COUNT(*) AS pagos, SUM(EXISTS (SELECT 1 FROM pagadores g WHERE g.pedido = p.id AND g.cliente IS NOT NULL)) AS com_cliente FROM pedidos p WHERE p.status = 'pago'")
# rodada 1798239857.689137

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
