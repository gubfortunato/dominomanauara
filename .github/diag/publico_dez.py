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

DIA = 86400000; DI = dict(aps=7, apq=15, ap1=30, apm=30, ap3u=90, ap3=90, ap12u=365, ap12=365)
nomes = {r['aparelho']: r['nome'] for r in q("SELECT aparelho, nome FROM jogadores_nome WHERE nome IS NOT NULL")}
usos = {}
for a, n in nomes.items(): usos.setdefault(nn(n), set()).add(a)
ped = q("SELECT d.aparelho, d.produto, d.pago_em, g.pessoa FROM pedidos d LEFT JOIN pagadores g ON g.pedido = d.id WHERE d.status = 'pago' AND d.aparelho IS NOT NULL ORDER BY d.pago_em")
pd = {}
for r in q("SELECT dia, aparelho, marca FROM pessoa_dia WHERE marca <> ''"): pd.setdefault(r['aparelho'], set()).add((r['dia'], r['marca']))
add('base', [len(nomes), len(ped), len(pd)])
visto = set(); out = []
for k, p in enumerate(ped):
    a = p['aparelho']; novo = a not in visto; visto.add(a)
    if not novo or p['pago_em'] < 1796097600000: continue
    n = nn(nomes.get(a))
    c = [q0 for q0 in ped[:k] if q0['aparelho'] != a and n and nn(nomes.get(q0['aparelho'])) == n and q0['pago_em'] + DI.get(q0['produto'], 30) * DIA > p['pago_em']]
    mesma_qq = any(q0['pessoa'] and q0['pessoa'] == p['pessoa'] and q0['aparelho'] != a and q0['pago_em'] + DI.get(q0['produto'], 30) * DIA > p['pago_em'] for q0 in ped[:k])
    out.append(dict(aviso=bool(c), verdade=any(q0['pessoa'] and q0['pessoa'] == p['pessoa'] for q0 in c), rede=any(pd.get(a, set()) & pd.get(q0['aparelho'], set()) for q0 in c), pal=len(str(nomes.get(a) or '').split()), tam=len(n), usos=len(usos.get(n, ())), qq=mesma_qq))
add('compras_em_aparelho_novo_dez', [len(out)])
f = lambda l: dict(avisaria=len(l), certas=sum(x['verdade'] for x in l), erradas=sum(not x['verdade'] for x in l))
av = [x for x in out if x['aviso']]
add('todas_iguais', [f(av)]); add('com_rede', [f([x for x in av if x['rede']])]); add('2_palavras', [f([x for x in av if x['pal'] >= 2])]); add('rede_ou_2pal', [f([x for x in av if x['rede'] or x['pal'] >= 2])])
add('tam_8', [f([x for x in av if x['tam'] >= 8])]); add('rede_ou_tam8', [f([x for x in av if x['rede'] or x['tam'] >= 8])])
add('pagou_com_plano_valendo_em_outro_aparelho', [sum(x['qq'] for x in out)])
add('detalhe', [dict(v=x['verdade'], r=x['rede'], p=x['pal'], t=x['tam'], u=x['usos']) for x in av])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
