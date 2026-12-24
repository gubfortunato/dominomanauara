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
def js(u, h=None):
    try: return json.loads(_u.urlopen(_u.Request(u, headers=dict({'User-Agent': 'diag'}, **(h or {}))), timeout=20).read())
    except Exception as x: return {'erro': repr(x)[:140]}
def doh(n, t): 
    g = js('https://dns.google/resolve?name=%s&type=%s' % (n, t)); c = js('https://cloudflare-dns.com/dns-query?name=%s&type=%s' % (n, t), {'accept': 'application/dns-json'})
    return {'n': n, 't': t, 'google': [g.get('Status'), [a['data'] for a in g.get('Answer', [])], g.get('erro')], 'cloudflare': [c.get('Status'), [a['data'] for a in c.get('Answer', [])], c.get('erro')]}
rc = js('https://rdap.verisign.com/com/v1/domain/dominomanauara.com'); add('dominio .com', [{'situacao': rc.get('status'), 'datas': [(e.get('eventAction'), e.get('eventDate')) for e in rc.get('events', [])], 'registrador': [((v.get('vcardArray') or [0, []])[1][1:2]) for v in rc.get('entities', []) if 'registrar' in v.get('roles', [])], 'erro': rc.get('erro')}])
add('abre o .com', [ver('http://dominomanauara.com/', segue=False), ver('http://www.dominomanauara.com/', segue=False), ver('https://www.dominomanauara.com/', segue=False), ver('http://dominomanauara.com/')])
add('erros de digitacao', [dict(n=n, r=js('https://dns.google/resolve?name=' + n + '&type=A').get('Status')) for n in ('dominomanauara.com', 'domino-manauara.com.br', 'dominomanaura.com.br', 'dominomanauaras.com.br', 'dominomanauara.app', 'dominomanauara.app.br')])
z('tabelas', "SELECT name FROM sqlite_master WHERE type='table' AND (name LIKE '%erro%' OR name LIKE '%partida%' OR name LIKE '%resultado%' OR name LIKE '%historico%' OR name LIKE '%jogou%')")
z('partidas por dia dele', "SELECT dia, n FROM partidas_dia WHERE dia>='2026-12-20' AND aparelho=(SELECT s.aparelho FROM suporte s JOIN mensagens m ON m.id=s.msg WHERE m.criado_em BETWEEN 1798150500000 AND 1798150680000 LIMIT 1) ORDER BY dia")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
