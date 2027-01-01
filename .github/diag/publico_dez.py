# suporte de uma conta. So SELECT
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
# suporte pedido pelo dono (20h14): a mesma conta, agora para devolver o acesso. So SELECT, resultado cifrado
import hashlib, unicodedata
ALVO = '076a89c23179cedfc61171fe400ecf01fb76b9a48a68fb82dd0cd688d684d900'
def n1(s): s = unicodedata.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode().lower().split(); return hashlib.sha256((s[0] if s else '').encode()).hexdigest()
H4 = lambda c: "strftime('%d/%m/%Y %H:%M', (" + c + " - 14400000) / 1000, 'unixepoch')"
ap = {r['aparelho'] for r in q("SELECT aparelho, nome FROM jogadores_nome WHERE nome <> ''") + q("SELECT aparelho, nome FROM apelidos_hist") if 'aparelho' in r and n1(r['nome']) == ALVO}
pl = [r for r in q("SELECT p.aparelho AS aparelho, p.codigo AS codigo, " + H4('p.ate') + " AS ate, (SELECT " + H4('ultimo') + " FROM jogadores j WHERE j.aparelho = p.aparelho) AS ultimo FROM planos p WHERE p.ate > " + str(A) + " AND EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago' AND d.produto = 'ap12u')") if r.get('aparelho') in ap]
add('conta', [{'ap': r['aparelho'][:8], 'codigo': r['codigo'], 'ate': r['ate'], 'ultimo': r['ultimo']} for r in pl])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
