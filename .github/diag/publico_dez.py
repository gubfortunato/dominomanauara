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
# 23/12 21h30: mesas com amigos funcionando? So contas (GET publico e SELECT), sem nome nem numero de mesa
z('agora', "SELECT datetime('now','-4 hours') AS manaus")
st, tx = pega('https://api.gubfort.workers.dev/vivo/mesas')
try:
    j = json.loads(tx); ms = j.get('mesas') or j if isinstance(j, dict) else j
    ms = ms if isinstance(ms, list) else []
    r = {}
    for m in ms:
        k = 'rapida' if m.get('publica') else 'amigos'; h = sum(1 for c in (m.get('cad') or []) if c and not c.get('bot')); d = r.setdefault(k, {'mesas': 0, 'gente': 0, 'com_1': 0, 'com_2': 0, 'com_3_ou_4': 0, 'com_dupla': 0})
        d['mesas'] += 1; d['gente'] += h; d['com_1' if h <= 1 else 'com_2' if h == 2 else 'com_3_ou_4'] += 1
        g = [bool(c and not c.get('bot')) for c in (m.get('cad') or [])]
        if len(g) == 4 and ((g[0] and g[2]) or (g[1] and g[3])): d['com_dupla'] += 1
    add('mesas jogando agora', [{'tipo': k, **v} for k, v in r.items()] + [{'status': st, 'chaves': list(j.keys())[:8] if isinstance(j, dict) else 'lista'}])
except Exception as e: add('mesas jogando agora', [{'erro': repr(e)[:200], 'st': st}])
import os, datetime as _d, urllib.request as _u, urllib.error as _e
ACC = os.environ.get('CLOUDFLARE_ACCOUNT_ID'); TK = os.environ.get('CLOUDFLARE_API_TOKEN')
def cf(url, corpo=None):
    try:
        r = _u.urlopen(_u.Request('https://api.cloudflare.com/client/v4' + url, data=json.dumps(corpo).encode() if corpo else None, headers={'Authorization': 'Bearer ' + TK, 'Content-Type': 'application/json'}), timeout=40); return json.loads(r.read())
    except _e.HTTPError as x: return {'erro': str(x.code) + ' ' + x.read().decode()[:160]}
    except Exception as x: return {'erro': repr(x)[:160]}
AG = _d.datetime.utcnow(); FIM = AG.strftime('%Y-%m-%dT%H:%M:%SZ'); INI = (AG - _d.timedelta(days=9)).strftime('%Y-%m-%dT00:00:00Z'); MES = AG.strftime('%Y-%m-01T00:00:00Z')
def g(conj, soma, dims, ini, extra='', lim=1000):
    q = 'query($a: string!, $i: Time!, $f: Time!) { viewer { accounts(filter: {accountTag: $a}) { x: %s(limit: %d, filter: {datetime_geq: $i, datetime_leq: $f%s}) { sum { %s } %s } } } }' % (conj, lim, extra, soma, 'dimensions { %s }' % dims if dims else '')
    j = cf('/graphql', {'query': q, 'variables': {'a': ACC, 'i': ini, 'f': FIM}})
    if j.get('errors') or j.get('erro'): return [{'erro': str(j.get('errors') or j.get('erro'))[:260]}]
    return [dict(x.get('dimensions') or {}, **x['sum']) for x in j['data']['viewer']['accounts'][0]['x']]
def dia(l, k='date'):
    o = {}
    for x in l:
        if 'erro' in x: return [x]
        d = o.setdefault(x[k], {k: x[k]}); st = x.get('status')
        for c, v in x.items():
            if isinstance(v, (int, float)): d[c] = d.get(c, 0) + v
        if st and st != 'success': d['nao_ok ' + st] = d.get('nao_ok ' + st, 0) + (x.get('requests') or 0)
    return [o[c] for c in sorted(o)]
W = g('workersInvocationsAdaptive', 'requests errors subrequests cpuTimeUs', 'date status', INI)
if 'erro' in W[0]: W = g('workersInvocationsAdaptive', 'requests errors subrequests', 'date status', INI)
add('worker por dia', dia(W))
add('mesas pedidos por dia', dia(g('durableObjectsInvocationsAdaptiveGroups', 'requests errors', 'date status', INI)))
add('mesas tempo por dia', dia(g('durableObjectsPeriodicGroups', 'activeTime cpuTime exceededCpuErrors exceededMemoryErrors inboundWebsocketMsgCount outboundWebsocketMsgCount rowsRead rowsWritten', 'date', INI)))
_db = json.loads(subprocess.run(['wrangler', 'd1', 'list', '--json'], capture_output=True, text=True).stdout or '[]'); DB = next((x['uuid'] for x in _db if x['name'] == 'dominomanauara'), '')
j = cf('/graphql', {'query': 'query($a: string!, $d: string!, $i: Date!, $f: Date!) { viewer { accounts(filter: {accountTag: $a}) { x: d1AnalyticsAdaptiveGroups(limit: 200, filter: {date_geq: $i, date_leq: $f, databaseId: $d}) { sum { readQueries writeQueries rowsRead rowsWritten } dimensions { date } } } } }', 'variables': {'a': ACC, 'd': DB, 'i': MES[:10], 'f': FIM[:10]}})
D1 = [{'erro': str(j.get('errors') or j.get('erro'))[:260]}] if j.get('errors') or j.get('erro') else [dict(x['dimensions'], **x['sum']) for x in j['data']['viewer']['accounts'][0]['x']]
add('banco por dia (mes)', sorted(D1, key=lambda x: x.get('date', '')))
add('worker hoje por hora', dia(g('workersInvocationsAdaptive', 'requests errors', 'datetimeHour status', (AG - _d.timedelta(hours=22)).strftime('%Y-%m-%dT%H:00:00Z')), 'datetimeHour'))
sb = cf('/accounts/' + str(ACC) + '/subscriptions'); add('assinatura', [{'erro': str(sb.get('erro') or sb.get('errors'))[:200]}] if not sb.get('result') else [{'plano': (x.get('rate_plan') or {}).get('public_name') or (x.get('rate_plan') or {}).get('id'), 'preco': x.get('price'), 'moeda': x.get('currency'), 'ate': x.get('current_period_end'), 'estado': x.get('state')} for x in sb['result']])
us = cf('/accounts/' + str(ACC) + '/workers/account-settings'); add('modelo de uso', [us.get('result') or {'erro': str(us.get('erro') or us.get('errors'))[:200]}])
add('ultima publicacao', [{'x': (cf('/accounts/' + str(ACC) + '/workers/scripts/api/settings').get('result') or {}).get('usage_model')}])
z('jogo por hora b', "SELECT dia, hora, online, offline, online_max, offline_max, medidas FROM jogo_hora ORDER BY dia, hora")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
