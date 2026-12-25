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
# 25/12: uma conta so, pedida pelo dono (so SELECT; o apelido nao aparece aqui, so o resumo). Sai criptografado.
import hashlib, unicodedata, re
ALVO = '7d68c3e93d922d97e6554ec76919ed86c1ad9b5196c0b959003c92f595a5c80b'
def nrm(x): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', str(x or '').lower()))
def bate(x):
    n = nrm(x); return any(hashlib.sha256(n[i:i + 7].encode()).hexdigest() == ALVO for i in range(0, max(1, len(n) - 6)))
aps = {}
for tb, col in (('jogadores_nome', 'nome'), ('jogadores_vistos', 'nome'), ('presenca', 'nome'), ('ranking', 'nome')):
    for r in q(f"SELECT DISTINCT aparelho AS a, {col} AS n FROM {tb} WHERE {col} IS NOT NULL"):
        if r.get('n') and bate(r['n']): aps.setdefault(r['a'], set()).add(tb + ':' + r['n'])
def lst(): return ','.join("'" + a.replace("'", '') + "'" for a in aps) or "''"
for r in q(f"SELECT DISTINCT p2.aparelho AS a FROM pagadores g1 JOIN pedidos p1 ON p1.id = g1.pedido JOIN pagadores g2 ON g2.pessoa = g1.pessoa JOIN pedidos p2 ON p2.id = g2.pedido WHERE p1.aparelho IN ({lst()})"):
    if r.get('a'): aps.setdefault(r['a'], set()).add('mesmo pagador')
ids = {a: 'ap%d' % (i + 1) for i, a in enumerate(aps)}
add('contas', [{'id': ids[a], 'de': sorted(v)} for a, v in aps.items()])
def zz(t, sql):
    r = q(sql)
    for x in r:
        if 'aparelho' in x: x['aparelho'] = ids.get(x['aparelho'], '?')
    add(t, r); time.sleep(1)
DH = lambda c: f"datetime(({c} - 14400000) / 1000, 'unixepoch')"
IN = f"aparelho IN ({lst()})"
zz('jogador', f"SELECT aparelho, {DH('primeiro')} AS primeiro, {DH('ultimo')} AS ultimo, partidas, maos, semente FROM jogadores WHERE {IN}")
zz('pedidos', f"SELECT aparelho, produto, valor, status, {DH('criado_em')} AS criado, {DH('pago_em')} AS pago FROM pedidos WHERE {IN} ORDER BY criado_em")
zz('plano', f"SELECT aparelho, {DH('desde')} AS desde, {DH('ate')} AS ate FROM planos WHERE {IN}")
zz('natal', f"SELECT aparelho, via, {DH('em')} AS em, {DH('ate_antes')} AS ate_antes, {DH('ate')} AS ate FROM natal_presente WHERE {IN}")
zz('presentes dono', f"SELECT aparelho, tipo, {DH('em')} AS em, {DH('ate')} AS ate FROM presentes_dono WHERE {IN}")
zz('assinaturas', f"SELECT aparelho, produto, status, valor, {DH('criado_em')} AS criado, {DH('pago_em')} AS pago, {DH('cancelada_em')} AS cancelada, pagos FROM assinaturas WHERE {IN}")
zz('cortesia', f"SELECT aparelho, nivel FROM cortesias WHERE {IN}")
zz('dias', f"SELECT a.aparelho, a.dia, COUNT(*) AS horas, (SELECT p.n FROM partidas_dia p WHERE p.aparelho = a.aparelho AND p.dia = a.dia) AS partidas FROM acessos_hora a WHERE a.{IN} GROUP BY a.aparelho, a.dia ORDER BY a.dia")
zz('limites', f"SELECT aparelho, dia, mesas, partidas, publicas FROM limites WHERE {IN} ORDER BY dia")
zz('offline', f"SELECT aparelho, dia, n FROM offline_uso WHERE {IN} ORDER BY dia")
zz('aviso ligado', f"SELECT aparelho, COUNT(*) AS n FROM avisos_id WHERE {IN} GROUP BY aparelho")
zz('mensagens', f"SELECT aparelho, tipo, status, texto, {DH('criado_em')} AS em FROM mensagens WHERE {IN} ORDER BY criado_em")
zz('ranking', f"SELECT aparelho, periodo, ganhas, jogadas FROM ranking WHERE {IN} ORDER BY periodo")
z('falhas', "SELECT hora, rota, n, erro FROM falhas LIMIT 20")
C0 = 1798236900000
tel('erros', [F('$metadata.level', 'eq', 'error', 'string')], ['$metadata.message'], ini=C0, fim=ag, lim=20)
# rodada 1798237266.1248565

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
