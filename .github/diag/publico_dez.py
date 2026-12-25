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
H = 3600000; d24 = 1798084800000
for h in (0, 6, 11, 12, 13, 15, 17, 19, 21, 22, 23): tel('rapida %02dh' % h, [F(TG, 'eq', 'POST /mesa/rapida', 'string')], [(ST, 'number')], ini=d24 + h * H, fim=d24 + (h + 1) * H, lim=10)
for dia, a in (('25/12', d24 + 86400000), ('24/12', d24), ('23/12', d24 - 86400000), ('22/12', d24 - 2 * 86400000)): tel('4xx ' + dia, [F(ST, 'gte', 400), F(ST, 'lt', 500)], [TG, (ST, 'number')], ini=a, fim=min(ag, a + 86400000), lim=100)
tel('volume 24/12', [F(ST, 'lt', 400)], [TG], ini=d24, fim=d24 + 86400000, lim=100)
tel('nulo codigo', [F('$metadata.message', 'includes', "reading 'codigo'", 'string')], ['$workers.eventType', '$workers.entrypoint', '$metadata.trigger'], lim=20)
r = cf('/accounts/%s/workers/observability/telemetry/query' % ACC, {'queryId': 'aud', 'view': 'events', 'limit': 5, 'timeframe': {'from': ag - 7 * 86400000, 'to': ag}, 'parameters': {'datasets': ['cloudflare-workers'], 'filters': [F('$metadata.message', 'includes', "reading 'codigo'", 'string')]}})
try:
    for e in (r['result']['events'] or {}).get('events', [])[:4]:
        add('evento nulo', [json.dumps({'t': e.get('timestamp'), 'src': str(e.get('source'))[:900], 'wt': (e.get('$workers') or {}).get('eventType'), 'oc': (e.get('$workers') or {}).get('outcome')}, ensure_ascii=False)])
except Exception as x: add('evento nulo', [repr(x), str(r)[:400]])
tel('avisos no log 3d', [F('$metadata.level', 'in', 'warn,error', 'string')], ['$metadata.message'], dias=3, lim=60)
tel('logs por mensagem 3d', [F('$metadata.type', 'eq', 'cf-worker', 'string')], ['$metadata.messageTemplate'], dias=2, lim=60)
tel('crons', [F('$workers.eventType', 'eq', 'cron', 'string')], ['$workers.outcome', '$metadata.trigger'], dias=3, lim=40)

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
