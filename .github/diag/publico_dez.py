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
H = 3600000; d24 = 1798084800000; DD = 86400000
tel('500 depois da correcao', [F(ST, 'gte', 500)], [TG], ini=d24 + 23 * H, fim=ag, lim=40)
tel('rapida depois da correcao', [F(TG, 'eq', 'POST /mesa/rapida', 'string')], [(ST, 'number')], ini=d24 + 23 * H, fim=ag, lim=10)
tel('erros depois da correcao', [F('$metadata.level', 'eq', 'error', 'string')], ['$metadata.message'], ini=d24 + 23 * H, fim=ag, lim=20)
tel('lentos', [F('$workers.wallTimeMs', 'gt', 4000), F('$workers.eventType', 'eq', 'fetch', 'string')], [TG], dias=2, lim=25)
z('agora', "SELECT datetime(unixepoch()-14400,'unixepoch') AS manaus")
z('planos vencidos com assinatura ativa', "SELECT COUNT(*) AS n FROM assinaturas a JOIN planos p ON p.aparelho=a.aparelho WHERE a.status='ativa' AND p.ate < unixepoch()*1000")
z('pagos sem plano', "SELECT COUNT(*) AS n FROM pedidos p WHERE p.status='pago' AND p.pago_em > unixepoch()*1000-6*86400000 AND NOT EXISTS (SELECT 1 FROM planos x WHERE x.aparelho=p.aparelho AND x.ate > unixepoch()*1000)")
z('pedidos presos em aberto ha mais de 3h', "SELECT produto, COUNT(*) AS n FROM pedidos WHERE status='aberto' AND criado_em < unixepoch()*1000-10800000 AND criado_em > unixepoch()*1000-5*86400000 GROUP BY produto")
z('presente natal: plano ligado', "SELECT n.via, COUNT(*) AS n, SUM(p.ate IS NOT NULL AND p.ate > unixepoch()*1000) AS valendo, SUM(p.ate IS NULL) AS sem_plano FROM natal_presente n LEFT JOIN planos p ON p.aparelho=n.aparelho GROUP BY n.via")
z('acabam', "SELECT date((ate-14400000)/1000,'unixepoch') AS dia, COUNT(*) AS n FROM planos WHERE ate BETWEEN unixepoch()*1000 AND unixepoch()*1000+9*86400000 GROUP BY dia")
z('bloqueios', "SELECT motivo, COUNT(*) AS n, SUM(em > unixepoch()*1000-3*86400000) AS n3d FROM bloqueios GROUP BY motivo ORDER BY n DESC LIMIT 12")
z('apelidos a trocar', "SELECT COUNT(*) AS n FROM apelidos_trocar")
z('mensagens 4 dias', "SELECT date((criado_em-14400000)/1000,'unixepoch') AS dia, tipo, status, COUNT(*) AS n FROM mensagens WHERE criado_em > unixepoch()*1000-4*86400000 GROUP BY dia, tipo, status ORDER BY dia")
z('abandonos 3d', "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%abandono%'")
z('avisos', "SELECT COUNT(*) AS n, SUM(ultimo_envio > unixepoch()*1000-86400000) AS enviados24h FROM avisos")
z('tamanho', "SELECT (SELECT COUNT(*) FROM jogadores) AS jogadores, (SELECT COUNT(*) FROM planos WHERE ate > unixepoch()*1000) AS socios, (SELECT COUNT(*) FROM presenca) AS presenca, (SELECT COUNT(*) FROM progresso) AS progresso, (SELECT MAX(LENGTH(dados)) FROM progresso) AS maior")
z('progresso perto do limite', "SELECT SUM(LENGTH(dados) > 50000) AS acima50k, SUM(LENGTH(dados) > 60000) AS acima60k FROM progresso")
z('relatorios', "SELECT dia, LENGTH(dados) AS t FROM relatorios ORDER BY dia DESC LIMIT 4")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
