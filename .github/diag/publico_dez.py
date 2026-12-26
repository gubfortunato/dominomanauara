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
# 25/12: uma conta (pedido do dono): progresso sumido (so SELECT; sem apelido, foto, perfil nem amigos). Sai criptografado
import hashlib, unicodedata, re
def nrm(x): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', str(x or '').lower()))
aps = set()
for r in q("SELECT DISTINCT t.aparelho AS a, t.nome AS n FROM jogadores_nome t JOIN planos l ON l.aparelho = t.aparelho WHERE l.ate > 1800849600000 AND l.ate < 1801100000000"):
    if hashlib.sha256(nrm(r.get('n'))[:5].encode()).hexdigest() == '904294d8c54b1c63e40832fa1d95bcde534b310df6d42882ce4baf28f3e0184a': aps.add(r['a'])
add('contas', [len(aps)])
LI = ','.join("'" + x.replace("'", '') + "'" for x in aps) or "''"
for x in q(f"SELECT dados, atualizado FROM progresso WHERE aparelho IN ({LI})"):
    d = json.loads(x['dados'])
    add('chaves', [k + ' ' + str(len(v)) for k, v in d.items()])
    for k, v in d.items():
        if k not in ('dmz-foto', 'dmz-perfil', 'dmz-amigos-conhecidos', 'dmz-cartao-medalhas'): add(k, [v[:3000]])
    try: p = json.loads(d.get('dmz-perfil') or '{}'); add('perfil sem nome', [{k: (v if k in ('nivel', 'idade', 'av') else '...') for k, v in p.items()}])
    except Exception as e: add('perfil sem nome', [repr(e)[:80]])
z('nv presenca', f"SELECT nv, tela, datetime((visto_em - 14400000) / 1000, 'unixepoch') AS visto FROM presenca WHERE aparelho IN ({LI})")
z('nv ranking', f"SELECT periodo, nv, ganhas, jogadas, datetime((atualizado - 14400000) / 1000, 'unixepoch') AS em FROM ranking WHERE aparelho IN ({LI}) ORDER BY atualizado")
z('nv calcada', f"SELECT periodo, nv, pontos, ganhas, jogadas, jogadas_gente FROM calcada WHERE aparelho IN ({LI}) ORDER BY periodo")
z('nv rede', f"SELECT nv, datetime((em - 14400000) / 1000, 'unixepoch') AS em FROM rede_gente WHERE aparelho IN ({LI})")
z('msgs', f"SELECT tipo, substr(texto, 1, 200) AS texto, versao, datetime((criado_em - 14400000) / 1000, 'unixepoch') AS em FROM mensagens WHERE criado_em > 1798250000000 ORDER BY criado_em DESC LIMIT 6")
C0 = 1798252200000   # 25/12 22h30
tel('erros', [F('$metadata.level', 'eq', 'error', 'string')], ['$metadata.message'], ini=C0, fim=ag, lim=20)
z('falhas', "SELECT hora, rota, n, erro FROM falhas LIMIT 20")
# rodada 1798252373.3489535

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
