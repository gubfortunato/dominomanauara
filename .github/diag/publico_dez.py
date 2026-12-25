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
def _p(u):
    r = _u.urlopen(_u.Request(u, headers={'User-Agent': 'Mozilla/5.0 (iPhone) Safari/604.1', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
def cf(corpo):
    try: return json.loads(_u.urlopen(_u.Request('https://api.cloudflare.com/client/v4/graphql', data=json.dumps(corpo).encode(), headers={'Authorization': 'Bearer ' + TK, 'Content-Type': 'application/json'}), timeout=40).read())
    except _e.HTTPError as x: return {'erro': str(x.code) + ' ' + x.read().decode()[:200]}
qg = 'query($a: string!, $i: Time!, $f: Time!) { viewer { accounts(filter: {accountTag: $a}) { x: workersInvocationsAdaptive(limit: 3000, filter: {datetime_geq: $i, datetime_leq: $f}) { sum { requests errors } dimensions { datetimeFiveMinutes status } } y: durableObjectsInvocationsAdaptiveGroups(limit: 3000, filter: {datetime_geq: $i, datetime_leq: $f}) { sum { requests errors } dimensions { datetimeFiveMinutes status } } } } }'
fim = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); j = cf({'query': qg, 'variables': {'a': ACC, 'i': '2026-12-25T00:30:00Z', 'f': fim}})
for nome in ('x', 'y'):
    o = {}
    try:
        for x in j['data']['viewer']['accounts'][0][nome]:
            d = o.setdefault(x['dimensions']['datetimeFiveMinutes'][11:16], {}); st = x['dimensions']['status']; d[st] = d.get(st, 0) + x['sum']['requests']; d['err'] = d.get('err', 0) + x['sum']['errors']
        add('worker' if nome == 'x' else 'mesas', [{'m': k, **o[k]} for k in sorted(o)][-32:])
    except Exception as e: add(nome, [{'erro': repr(e)[:100], 'j': str(j)[:300]}])
j = json.loads(_p('https://api.gubfort.workers.dev/vivo/mesas')[1]); add('mesas online agora', [{'publica': v.get('publica'), 'on': v.get('on'), 'livres': v.get('livres'), 'tipos': [(c or {}).get('tipo') for c in v.get('cad') or []], 'partida': v.get('partida'), 'mao': v.get('mao'), 'fechada': v.get('fechada')} for v in j.get('mesas') or []] + [{'fora': (j.get('fora') or {}).get('n'), 'app': (j.get('fora') or {}).get('app')}])
z('jogo_hora', "SELECT hora, online, offline, medidas, online_max FROM jogo_hora WHERE dia='2026-12-24' ORDER BY hora DESC LIMIT 5")
z('presenca', "SELECT tela, modo, COUNT(*) AS n FROM presenca WHERE visto_em > (unixepoch()*1000-120000) GROUP BY tela, modo")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
