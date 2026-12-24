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
import os, datetime as _d, urllib.request as _u, urllib.error as _e, ssl, socket
ACC = os.environ.get('CLOUDFLARE_ACCOUNT_ID'); TK = os.environ.get('CLOUDFLARE_API_TOKEN')
UAS = {'iphone': 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.6 Mobile/15E148 Safari/604.1', 'instagram': 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Instagram 400.0.0.0'}
class NR(_u.HTTPRedirectHandler):
    def redirect_request(self, *a): return None
def ver(u, ua='iphone', segue=True):
    t = time.time()
    try:
        o = _u.build_opener() if segue else _u.build_opener(NR); r = o.open(_u.Request(u, headers={'User-Agent': UAS[ua]}), timeout=20); b = r.read(); return {'u': u, 'ua': ua, 'st': r.status, 'kb': len(b) // 1024, 'fim': r.geturl(), 'srv': r.headers.get('server'), 'seg': round(time.time() - t, 2)}
    except _e.HTTPError as x: return {'u': u, 'ua': ua, 'st': x.code, 'para': x.headers.get('location'), 'srv': x.headers.get('server')}
    except Exception as x: return {'u': u, 'ua': ua, 'erro': repr(x)[:180]}
add('site', [ver('https://dominomanauara.com.br/'), ver('https://dominomanauara.com.br/', 'instagram'), ver('http://dominomanauara.com.br/', segue=False), ver('https://www.dominomanauara.com.br/', segue=False), ver('http://www.dominomanauara.com.br/', segue=False), ver('https://dominomanauara.com.br/versao.txt'), ver('https://dominomanauara.com.br/sw.js'), ver('https://dominomanauara.com.br/index.html'), ver('https://gubfortunato.github.io/dominomanauara/', segue=False), ver('https://api.gubfort.workers.dev/saude'), ver('https://dominomanauara.com/', segue=False)])
def dns(n):
    try: return sorted({x[4][0] for x in socket.getaddrinfo(n, 443)})
    except Exception as x: return repr(x)[:80]
add('dns', [{'n': n, 'ip': dns(n)} for n in ('dominomanauara.com.br', 'www.dominomanauara.com.br')])
def cert(n):
    try:
        with socket.create_connection((n, 443), timeout=15) as k, ssl.create_default_context().wrap_socket(k, server_hostname=n) as w: c = w.getpeercert(); return {'n': n, 'ate': c['notAfter'], 'nomes': [x[1] for x in c['subjectAltName']]}
    except Exception as x: return {'n': n, 'erro': repr(x)[:160]}
add('certificado', [cert('dominomanauara.com.br'), cert('www.dominomanauara.com.br')])
def cf(url, corpo=None):
    try: return json.loads(_u.urlopen(_u.Request('https://api.cloudflare.com/client/v4' + url, data=json.dumps(corpo).encode() if corpo else None, headers={'Authorization': 'Bearer ' + TK, 'Content-Type': 'application/json'}), timeout=40).read())
    except _e.HTTPError as x: return {'erro': str(x.code) + ' ' + x.read().decode()[:160]}
qg = 'query($a: string!, $i: Time!, $f: Time!) { viewer { accounts(filter: {accountTag: $a}) { x: workersInvocationsAdaptive(limit: 3000, filter: {datetime_geq: $i, datetime_leq: $f}) { sum { requests errors } dimensions { datetimeMinute status } } } } }'
j = cf('/graphql', {'query': qg, 'variables': {'a': ACC, 'i': '2026-12-24T20:55:00Z', 'f': '2026-12-24T21:45:00Z'}}); o = {}
for x in ((((j.get('data') or {}).get('viewer') or {}).get('accounts') or [{}])[0].get('x') or []):
    d = o.setdefault(x['dimensions']['datetimeMinute'][11:16], {'ok': 0}); st = x['dimensions']['status']; d['ok' if st == 'success' else st] = d.get('ok' if st == 'success' else st, 0) + x['sum']['requests']; d['err'] = d.get('err', 0) + x['sum']['errors']
add('servidor por minuto (UTC)', [{'m': k, **o[k]} for k in sorted(o)] or [{'erro': str(j)[:300]}])
def st(u):
    try: return json.loads(_u.urlopen(_u.Request(u, headers={'User-Agent': 'diag'}), timeout=20).read())
    except Exception as x: return {'erro': repr(x)[:120]}
gi = st('https://www.githubstatus.com/api/v2/incidents.json'); add('github incidentes', [{'nome': x['name'], 'ini': x['created_at'], 'fim': x.get('resolved_at'), 'impacto': x['impact'], 'pecas': [c['name'] for c in x.get('components', [])]} for x in gi.get('incidents', [])[:5]] or [gi])
ci = st('https://www.cloudflarestatus.com/api/v2/incidents.json'); add('cloudflare incidentes', [{'nome': x['name'], 'ini': x['created_at'], 'fim': x.get('resolved_at'), 'impacto': x['impact']} for x in ci.get('incidents', [])[:8]] or [ci])
z('gente por hora', "SELECT dia, hora, COUNT(*) AS n FROM acessos_hora WHERE dia IN ('2026-12-24','2026-12-23','2026-12-17') AND hora BETWEEN 15 AND 18 GROUP BY dia, hora ORDER BY hora, dia")
z('novos por hora', "SELECT strftime('%H', (primeiro-14400000)/1000,'unixepoch') AS h, COUNT(*) AS n FROM jogadores WHERE semente=0 AND primeiro>=1798084800000 GROUP BY h ORDER BY h")
z('colunas mensagens', "SELECT name FROM pragma_table_info('mensagens')")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
