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
quant('tempo por pedido 24/12', [EV, EN, F(TG, 'in', 'GET /ranking,GET /rede/jogou,GET /turma,GET /campeoes,POST /offline,POST /natal,GET /plano,POST /mesa/rapida,POST /mesa/nova,POST /presenca,GET /vivo/mesas,GET /rede,POST /rede/pedir,GET /vivo/hoje,POST /pagar,GET /precos,POST /progresso,GET /saude,GET /quarta/placar,GET /ranking/campeao,GET /caixa,GET /foto/status,GET /suporte', 'string')], [TG], d24, d24 + DD, 60)
CL = '$workers.event.request.cf.colo'
tel('onde o servidor roda 24/12', [EV, EN, F(TG, 'eq', 'GET /plano', 'string')], [CL, '$workers.event.request.cf.city'], ini=d24, fim=d24 + DD, lim=25)
tel('colo geral', [EV, EN, F(TG, 'eq', 'POST /presenca', 'string')], [CL], ini=d24, fim=d24 + DD, lim=25)
quant('plano por colo', [EV, EN, F(TG, 'eq', 'GET /plano', 'string')], [CL], d24, d24 + DD, 12)
quant('hoje por colo', [EV, EN, F(TG, 'eq', 'GET /vivo/hoje', 'string')], [CL], d24, d24 + DD, 12)
quant('mesas (DO) por tipo', [F('$workers.entrypoint', 'eq', 'Mesa', 'string'), EN], [TG], d24, d24 + DD, 25)
quant('mesas ws', [F('$workers.eventType', 'eq', 'hibernatableWebSocket', 'string'), EN], ['$workers.eventType'], d24, d24 + DD, 5)
r = cf('/accounts/%s/d1/database' % ACC); add('bancos', [json.dumps({k: v for k, v in x.items() if k not in ('uuid', 'name')}) for x in r.get('result') or []] or [str(r)[:300]])
for x in r.get('result') or []:
    if x.get('name') == 'dominomanauara':
        y = cf('/accounts/%s/d1/database/%s' % (ACC, x['uuid'])); add('banco', [json.dumps({k: v for k, v in (y.get('result') or {}).items() if k not in ('uuid', 'name')})])
        for sql in ('SELECT 1 AS um', 'SELECT COUNT(*) AS n FROM jogadores'):
            y = cf('/accounts/%s/d1/database/%s/query' % (ACC, x['uuid']), {'sql': sql}); add('meta', [json.dumps(((y.get('result') or [{}])[0]).get('meta'))])
y = cf('/accounts/%s/workers/scripts/api/settings' % ACC); add('config', [json.dumps({k: v for k, v in (y.get('result') or {}).items() if k in ('placement', 'usage_model', 'compatibility_date', 'observability', 'limits', 'placement_mode')})] if y.get('result') else [str(y)[:300]])

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
