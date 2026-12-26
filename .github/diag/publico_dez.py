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
C0 = 1798233134000   # depois da subida
ENT = '$workers.entrypoint'; CL = '$workers.event.request.cf.colo'

# 25/12: queixa "nao deixa jogar" (so SELECT; sem apelido nem aparelho na saida)
AL = "(SELECT aparelho FROM mensagens WHERE tipo = 'problema' ORDER BY criado_em DESC LIMIT 1)"
z('msg colunas', "SELECT name FROM pragma_table_info('mensagens')")
z('ultimas queixas', "SELECT datetime((criado_em - 14400000) / 1000, 'unixepoch') AS em, tipo, substr(texto, 1, 260) AS texto, versao FROM mensagens WHERE criado_em > 1797700000000 ORDER BY criado_em DESC LIMIT 40")
z('ritmo dele', f"SELECT dia, jogadas, rapidas, ROUND(soma_ms * 1.0 / MAX(1, jogadas)) AS media_ms, sem_app FROM ritmo WHERE aparelho = {AL} ORDER BY dia DESC LIMIT 14")
z('ritmo geral', "SELECT dia, SUM(jogadas) AS j, COUNT(*) AS ap, ROUND(SUM(soma_ms) * 1.0 / SUM(jogadas)) AS media_ms FROM ritmo WHERE dia >= '2026-12-14' GROUP BY dia ORDER BY dia")
z('ritmo faixas', "SELECT dia, SUM(m < 5000) AS a5, SUM(m >= 5000 AND m < 8000) AS a8, SUM(m >= 8000 AND m < 12000) AS a12, SUM(m >= 12000) AS mais12 FROM (SELECT dia, soma_ms * 1.0 / jogadas AS m FROM ritmo WHERE jogadas >= 10 AND dia >= '2026-12-14') GROUP BY dia ORDER BY dia")
z('presenca dele', f"SELECT tela, modo, detalhe, datetime((visto_em - 14400000) / 1000, 'unixepoch') AS visto FROM presenca WHERE aparelho = {AL}")
z('partidas dele', f"SELECT dia, n FROM partidas_dia WHERE aparelho = {AL} ORDER BY dia DESC LIMIT 10")
U = '$workers.event.request.path'
z0 = 1798171200000
tel('ws por mesa 21h-22h05', [EV, EN, F(U, 'ends_with', '/ws', 'string'), F(ENT, 'is_null', None, 'string') if False else EN], [U, (ST, 'number')], ini=z0 + 21 * H, fim=z0 + 22 * H + 300000, lim=60)
tel('tipos', [EN], ['$workers.eventType', '$workers.outcome'], ini=z0 + 21 * H, fim=z0 + 22 * H + 300000, lim=30)
tel('erros', [F('$metadata.level', 'eq', 'error', 'string')], ['$metadata.message'], ini=z0 + 18 * H, fim=ag, lim=20)
z('falhas', "SELECT hora, rota, n, erro FROM falhas LIMIT 20")
# rodada 1798251436.7695513

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
