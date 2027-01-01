# suporte do dono, uma conta. So SELECT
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
# suporte pedido pelo dono: uma conta, pelo sha256 da 1a palavra do apelido. So SELECT, resultado cifrado; sem codigo de socio
import hashlib, unicodedata
ALVO = '076a89c23179cedfc61171fe400ecf01fb76b9a48a68fb82dd0cd688d684d900'
def n1(s): s = unicodedata.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode().lower().split(); return hashlib.sha256((s[0] if s else '').encode()).hexdigest()
nomes = {}
for r in q("SELECT aparelho, nome FROM jogadores_nome WHERE nome <> ''") + q("SELECT aparelho, nome FROM apelidos_hist"):
    if 'aparelho' in r and n1(r['nome']) == ALVO: nomes.setdefault(r['aparelho'], set()).add(r['nome'])
add('achados', [{'aparelhos': len(nomes)}])
H4 = lambda c: "strftime('%d/%m/%Y %H:%M', (" + c + " - 14400000) / 1000, 'unixepoch')"
if nomes:
    dentro = ','.join("'" + re_ + "'" for re_ in nomes if all(ch.isalnum() or ch == '-' for ch in re_))
    pl = {r['aparelho']: r for r in q("SELECT aparelho, " + H4('ate') + " AS ate, " + H4('desde') + " AS desde, ate > " + str(A) + " AS vale FROM planos WHERE aparelho IN (" + dentro + ")") if 'aparelho' in r}
    pd = q("SELECT aparelho, produto, valor, status, " + H4('criado_em') + " AS criado, " + H4('pago_em') + " AS pago FROM pedidos WHERE aparelho IN (" + dentro + ") ORDER BY criado_em")
    jg = {r['aparelho']: r for r in q("SELECT aparelho, " + H4('primeiro') + " AS primeiro, " + H4('ultimo') + " AS ultimo, partidas FROM jogadores WHERE aparelho IN (" + dentro + ")") if 'aparelho' in r}
    pr = {r['aparelho']: r for r in q("SELECT aparelho, nv, tela, modo, " + H4('visto_em') + " AS visto FROM presenca WHERE aparelho IN (" + dentro + ")") if 'aparelho' in r}
    sp = q("SELECT aparelho, de, substr(texto, 1, 300) AS texto, " + H4('em') + " AS em FROM suporte WHERE aparelho IN (" + dentro + ") ORDER BY em")
    out = []
    for a, ns in nomes.items():
        out.append({'ap': a[:8], 'nomes': sorted(ns), 'plano': {k: v for k, v in (pl.get(a) or {}).items() if k != 'aparelho'}, 'pedidos': [{k: v for k, v in x.items() if k != 'aparelho'} for x in pd if x.get('aparelho') == a], 'jogo': {k: v for k, v in (jg.get(a) or {}).items() if k != 'aparelho'}, 'presenca': {k: v for k, v in (pr.get(a) or {}).items() if k != 'aparelho'}, 'suporte': [{k: v for k, v in x.items() if k != 'aparelho'} for x in sp if x.get('aparelho') == a]})
    out.sort(key=lambda x: (not x['plano'], not x['pedidos']))
    add('contas', out)
z('falhas_hoje', "SELECT hora, rota, n, substr(erro,1,120) AS erro FROM falhas WHERE hora >= '2027-01-01T08' ORDER BY hora DESC LIMIT 20")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
