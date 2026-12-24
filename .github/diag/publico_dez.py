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
add('dns publico', [doh('dominomanauara.com.br', 'A'), doh('dominomanauara.com.br', 'AAAA'), doh('dominomanauara.com.br', 'NS'), doh('www.dominomanauara.com.br', 'A'), doh('dominomanauara.com', 'A'), doh('dominomanauara.com', 'NS')])
rd = js('https://rdap.registro.br/domain/dominomanauara.com.br'); add('registro do dominio', [{'situacao': rd.get('status'), 'datas': [(e.get('eventAction'), e.get('eventDate')) for e in rd.get('events', [])], 'erro': rd.get('erro')}])
z('pedidos dele', "SELECT produto, valor, status, datetime((criado_em-14400000)/1000,'unixepoch') AS criado, datetime((pago_em-14400000)/1000,'unixepoch') AS pago FROM pedidos WHERE aparelho=(SELECT s.aparelho FROM suporte s JOIN mensagens m ON m.id=s.msg WHERE m.criado_em BETWEEN 1798150500000 AND 1798150680000 LIMIT 1) ORDER BY criado_em DESC LIMIT 15")
z('plano dele', "SELECT datetime((ate-14400000)/1000,'unixepoch') AS ate, datetime((desde-14400000)/1000,'unixepoch') AS desde FROM planos WHERE aparelho=(SELECT s.aparelho FROM suporte s JOIN mensagens m ON m.id=s.msg WHERE m.criado_em BETWEEN 1798150500000 AND 1798150680000 LIMIT 1)")
z('assinatura dele', "SELECT produto, status, valor, pagos, datetime((criado_em-14400000)/1000,'unixepoch') AS criado, datetime((pago_em-14400000)/1000,'unixepoch') AS pago, datetime((cancelada_em-14400000)/1000,'unixepoch') AS cancelada FROM assinaturas WHERE aparelho=(SELECT s.aparelho FROM suporte s JOIN mensagens m ON m.id=s.msg WHERE m.criado_em BETWEEN 1798150500000 AND 1798150680000 LIMIT 1) ORDER BY criado_em DESC LIMIT 5")
z('presente dele', "SELECT datetime((ate-14400000)/1000,'unixepoch') AS ate FROM natal_presente WHERE aparelho=(SELECT s.aparelho FROM suporte s JOIN mensagens m ON m.id=s.msg WHERE m.criado_em BETWEEN 1798150500000 AND 1798150680000 LIMIT 1)")
z('acessos dele hoje', "SELECT dia, hora FROM acessos_hora WHERE dia>='2026-12-23' AND aparelho=(SELECT s.aparelho FROM suporte s JOIN mensagens m ON m.id=s.msg WHERE m.criado_em BETWEEN 1798150500000 AND 1798150680000 LIMIT 1) ORDER BY dia, hora")
z('funil hoje mais usados', "SELECT passo, SUM(n) AS n FROM funil_uso WHERE dia='2026-12-24' GROUP BY passo ORDER BY n DESC LIMIT 60")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
