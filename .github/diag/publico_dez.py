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

import hashlib, unicodedata, re
def nn(s): return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', str(s or '').lower()))
def hh(s): return hashlib.sha256(('dmz-ct|' + s).encode()).hexdigest()[:12]
D = lambda c: f"datetime(({c}-14400000)/1000,'unixepoch')"

nomes = q("SELECT aparelho, nome FROM jogadores_nome"); m = q(f"SELECT nome FROM mensagens WHERE id = 240"); alvo = nn(m[0]['nome'])
aps = [r['aparelho'] for r in nomes if r.get('nome') and nn(r['nome']) == alvo]; add('iguais', [len(aps)])
for a in aps:
    add('pag', [dict(ap=hh(a), l=[dict(produto=r['produto'], em=r['em'], pessoa=hh(r['pessoa'] or '-') if r.get('pessoa') else None, cli=hh(r['cliente']) if r.get('cliente') else None) for r in q(f"SELECT d.produto, {D('d.pago_em')} AS em, g.pessoa, g.cliente FROM pedidos d LEFT JOIN pagadores g ON g.pedido = d.id WHERE d.aparelho = '{a}' AND d.status = 'pago' ORDER BY d.pago_em")], codigo=len(q(f"SELECT codigo FROM progresso_codigos WHERE aparelho = '{a}'")), membro=q(f"SELECT COUNT(*) AS n FROM turma_membros WHERE aparelho = '{a}'"))])
add('erros', q(f"SELECT rota, erro, n, hora FROM falhas ORDER BY rowid DESC LIMIT 6"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
