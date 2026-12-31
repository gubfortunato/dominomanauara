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

m = q("SELECT nome, status FROM mensagens WHERE id = 240"); alvo = nn(m[0]['nome'])
aps = [r['aparelho'] for r in q("SELECT aparelho, nome FROM jogadores_nome") if r.get('nome') and nn(r['nome']) == alvo]
for a in aps:
    p = q(f"SELECT codigo, {D('ate')} AS ate FROM planos WHERE aparelho = '{a}'"); n = q(f"SELECT COUNT(*) AS n, MAX({D('pago_em')}) AS ultimo FROM pedidos WHERE aparelho = '{a}' AND status = 'pago'")
    antiga = n[0]['n'] == 2 and str(n[0]['ultimo']).startswith('2026-12-22')
    add('conta', [dict(ap=hh(a), antiga=antiga, compras=n[0], ate=(p[0]['ate'] if p else None), codigo=(p[0]['codigo'] if p and antiga else None))])
add('msg', [dict(status=m[0]['status'])])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
