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
C0 = 1798185908000   # 3.64.34 no ar
ENT = '$workers.entrypoint'; CL = '$workers.event.request.cf.colo'
z('inscritos', "SELECT COUNT(*) AS n FROM avisos")
z('ja sairam', "SELECT chave, COUNT(*) AS n FROM avisos_ev WHERE chave LIKE 'natal26:%' GROUP BY 1")
z('presentes', "SELECT via, COUNT(*) AS n FROM natal_presente GROUP BY 1")
z('presentes por dia', "SELECT date(em/1000-14400,'unixepoch') AS d, via, COUNT(*) AS n FROM natal_presente GROUP BY 1,2")
z('convites', "SELECT tipo, COUNT(*) AS n FROM natal_convite GROUP BY 1")
z('quem trouxe alguem', "SELECT COUNT(DISTINCT padrinho) AS n FROM natal_presente WHERE via='convite'")
z('passos', "SELECT dia, passo, COUNT(*) AS linhas FROM funil_uso WHERE passo LIKE 'natal-%' GROUP BY 1,2 ORDER BY 1,2")
z('alcance: pode convidar (tem convite)', "SELECT COUNT(DISTINCT a.id) AS n FROM avisos a JOIN avisos_id i ON i.endpoint=a.endpoint JOIN natal_convite c ON c.aparelho=i.aparelho WHERE i.aparelho NOT IN (SELECT aparelho FROM bloqueios) AND i.aparelho NOT IN (SELECT aparelho FROM jogadores_nome WHERE menor = 1)")
z('alcance: ainda sem presente e sem plano', "SELECT COUNT(DISTINCT a.id) AS n FROM avisos a JOIN avisos_id i ON i.endpoint=a.endpoint WHERE i.aparelho NOT IN (SELECT aparelho FROM bloqueios) AND i.aparelho NOT IN (SELECT aparelho FROM jogadores_nome WHERE menor = 1) AND NOT EXISTS (SELECT 1 FROM avisos_id i2 JOIN planos p ON p.aparelho=i2.aparelho WHERE i2.endpoint=a.endpoint AND p.ate>(CAST(strftime('%s','now') AS INTEGER)*1000)) AND NOT EXISTS (SELECT 1 FROM natal_presente n WHERE n.aparelho=i.aparelho)")
z('alcance: nenhum dos dois', "SELECT COUNT(DISTINCT a.id) AS n FROM avisos a JOIN avisos_id i ON i.endpoint=a.endpoint WHERE i.aparelho NOT IN (SELECT aparelho FROM bloqueios) AND i.aparelho NOT IN (SELECT aparelho FROM jogadores_nome WHERE menor = 1) AND NOT EXISTS (SELECT 1 FROM avisos_id i3 JOIN natal_convite c ON c.aparelho=i3.aparelho WHERE i3.endpoint=a.endpoint) AND EXISTS (SELECT 1 FROM avisos_id i2 JOIN planos p ON p.aparelho=i2.aparelho WHERE i2.endpoint=a.endpoint AND p.ate>(CAST(strftime('%s','now') AS INTEGER)*1000))")
z('pausa', "SELECT chave FROM marcos WHERE chave LIKE 'natal26%'")
z('caixa agora', "SELECT id, chave, titulo, url, em FROM caixa ORDER BY id DESC LIMIT 6")
# rodada 1798214777.0774632

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
