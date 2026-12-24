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
z('msgs da hora', "SELECT COUNT(*) AS n, MIN(datetime((criado_em-14400000)/1000,'unixepoch')) AS a FROM mensagens WHERE criado_em BETWEEN 1798150500000 AND 1798150680000")
z('pedidos dele', "SELECT produto, valor, status, marca IS NOT NULL AS marca, datetime((criado_em-14400000)/1000,'unixepoch') AS criado, datetime((pago_em-14400000)/1000,'unixepoch') AS pago, substr(checkout,1,4) AS ck FROM pedidos WHERE aparelho=(SELECT aparelho FROM mensagens WHERE criado_em BETWEEN 1798150500000 AND 1798150680000 ORDER BY id DESC LIMIT 1) ORDER BY criado_em DESC LIMIT 15")
z('plano dele', "SELECT datetime((ate-14400000)/1000,'unixepoch') AS ate, datetime((desde-14400000)/1000,'unixepoch') AS desde FROM planos WHERE aparelho=(SELECT aparelho FROM mensagens WHERE criado_em BETWEEN 1798150500000 AND 1798150680000 ORDER BY id DESC LIMIT 1)")
z('assinatura dele', "SELECT produto, status, valor, pagos, datetime((criado_em-14400000)/1000,'unixepoch') AS criado, datetime((cancelada_em-14400000)/1000,'unixepoch') AS cancelada FROM assinaturas WHERE aparelho=(SELECT aparelho FROM mensagens WHERE criado_em BETWEEN 1798150500000 AND 1798150680000 ORDER BY id DESC LIMIT 1) ORDER BY criado_em DESC LIMIT 5")
z('presente dele', "SELECT via, datetime((ate-14400000)/1000,'unixepoch') AS ate, datetime((em-14400000)/1000,'unixepoch') AS em FROM natal_presente WHERE aparelho=(SELECT aparelho FROM mensagens WHERE criado_em BETWEEN 1798150500000 AND 1798150680000 ORDER BY id DESC LIMIT 1)")
z('uso dele', "SELECT dia, n FROM partidas_dia WHERE aparelho=(SELECT aparelho FROM mensagens WHERE criado_em BETWEEN 1798150500000 AND 1798150680000 ORDER BY id DESC LIMIT 1) ORDER BY dia DESC LIMIT 5")
z('pedidos por situacao 7d', "SELECT date((criado_em-14400000)/1000,'unixepoch') AS dia, produto, status, COUNT(*) AS n FROM pedidos WHERE criado_em > 1798084800000-6*86400000 GROUP BY dia, produto, status ORDER BY dia DESC, produto, status")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
