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
H = 3600000; d24 = 1798084800000; UA = '$workers.event.request.headers.user-agent'
for nome, a in (('24', d24), ('23', d24 - 86400000), ('22', d24 - 2 * 86400000), ('21', d24 - 3 * 86400000)): tel('volume quarta ' + nome, [F(TG, 'in', 'GET /quarta/placar,GET /vivo/mesas,POST /presenca,GET /segunda/placar,GET /sexta/placar', 'string')], [TG], ini=a, fim=a + 86400000, lim=20)
for h in (1, 4, 8, 12, 16, 20, 23): tel('quarta por hora %02dh' % h, [F(TG, 'eq', 'GET /quarta/placar', 'string')], ['$workers.event.request.headers.user-agent'], ini=d24 + h * H, fim=d24 + (h + 1) * H, lim=12)
tel('quarta por cidade 24', [F(TG, 'eq', 'GET /quarta/placar', 'string')], ['$workers.event.request.cf.city', '$workers.event.request.headers.user-agent'], ini=d24, fim=d24 + 86400000, lim=20)
r = cf('/accounts/%s/workers/observability/telemetry/query' % ACC, {'queryId': 'aud', 'view': 'events', 'limit': 1, 'timeframe': {'from': d24 + 20 * H, 'to': d24 + 21 * H}, 'parameters': {'datasets': ['cloudflare-workers'], 'filters': [F(TG, 'eq', 'GET /quarta/placar', 'string')]}})
try:
    e = r['result']['events']['events'][0]; add('campos', [json.dumps(sorted((e.get('$workers') or {}).get('event', {}).get('request', {}).keys())), json.dumps(sorted(((e.get('$workers') or {}).get('event', {}).get('request', {}).get('headers') or {}).keys())), json.dumps(sorted(((e.get('$workers') or {}).get('event', {}).get('request', {}).get('cf') or {}).keys())), json.dumps({k: v for k, v in (e.get('$metadata') or {}).items() if k in ('type', 'level', 'trigger', 'origin', 'service')})])
except Exception as x: add('campos', [repr(x), str(r)[:600]])
tel('log dos aparelhos 3d', [F('$metadata.message', 'includes', 'cliente:', 'string')], ['$metadata.message'], dias=3, lim=80)
tel('ua dos 500 da rapida', [F(TG, 'eq', 'POST /mesa/rapida', 'string'), F(ST, 'eq', 500)], ['$workers.event.request.headers.user-agent'], dias=2, lim=200)
tel('origem dos 403 da rapida 24', [F(TG, 'eq', 'POST /mesa/rapida', 'string'), F(ST, 'eq', 403)], ['$workers.event.request.headers.origin'], dias=2, lim=20)
tel('404 responder', [F(TG, 'eq', 'POST /rede/responder', 'string')], [(ST, 'number'), '$workers.event.request.headers.user-agent'], dias=3, lim=60)
tel('progresso 429', [F(TG, 'eq', 'POST /progresso', 'string'), F(ST, 'eq', 429)], ['$workers.event.request.headers.user-agent'], dias=4, lim=30)
tel('tempo longo', [F('$workers.wallTimeMs', 'gt', 5000)], [TG, '$workers.eventType'], dias=2, lim=40)

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
