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

INI = 1798257600000   # 26/12/2026 0h de Manaus
ped = q(f"SELECT d.id, d.aparelho, d.produto, d.valor, d.status, d.criado_em AS cri, d.pago_em AS pag, {D('d.criado_em')} AS criado, {D('d.pago_em')} AS pago, g.pessoa FROM pedidos d LEFT JOIN pagadores g ON g.pedido = d.id WHERE d.criado_em >= {INI} OR d.pago_em >= {INI}")
add('total', [len(ped), sum(1 for p in ped if p.get('status') == 'pago')])
# junta por pessoa (Asaas) e por aparelho
grupo = {}
for p in ped:
    if p['status'] != 'pago': continue
    grupo.setdefault(p['pessoa'] or p['aparelho'], []).append(p)
suspeitos = {k: v for k, v in grupo.items() if len(v) >= 2 or (any(abs(x['valor'] - 12.9) < .01 for x in v) and any(x['produto'] == 'aps' for x in v))}
add('quantos', [len(suspeitos)])
for k, v in suspeitos.items():
    aps = {x['aparelho'] for x in v}
    add('pessoa', [dict(pag=[dict(ap=hh(x['aparelho'])[:6], prod=x['produto'], v=x['valor'], pago=x['pago']) for x in sorted(v, key=lambda x: x['pag'])],
        contas=[dict(ap=hh(a)[:6], nome=(q(f"SELECT nome FROM jogadores_nome WHERE aparelho = '{a}'") or [{}])[0].get('nome'), jog=q(f"SELECT {D('primeiro')} AS de, {D('ultimo')} AS ate, partidas AS n FROM jogadores WHERE aparelho = '{a}'"), plano=q(f"SELECT {D('ate')} AS ate FROM planos WHERE aparelho = '{a}'"), natal=q(f"SELECT via, {D('ate')} AS ate FROM natal_presente WHERE aparelho = '{a}'")) for a in aps])])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
