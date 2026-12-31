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

INI = 1798257600000
tabs = q("SELECT name, sql FROM sqlite_master WHERE type = 'table' AND sql LIKE '%aparelho%'"); add('tabelas', [','.join(x['name'] for x in tabs)])
# a pessoa que pagou 5,90 duas vezes e 12,90
ped = q(f"SELECT d.aparelho, d.produto, g.pessoa FROM pedidos d JOIN pagadores g ON g.pedido = d.id WHERE d.status = 'pago' AND d.pago_em >= {INI}")
por = {}
for p in ped: por.setdefault(p['pessoa'], []).append(p)
alvo = [k for k, v in por.items() if k and sum(x['produto'] == 'aps' for x in v) == 2 and any(x['produto'] == 'ap1' for x in v)]
add('alvo', [len(alvo)])
nomes = q("SELECT aparelho, nome, em FROM jogadores_nome")
if len(alvo) == 1:
    meus = {x['aparelho'] for x in por[alvo[0]]}; nm = {nn(r['nome']) for r in nomes if r['aparelho'] in meus and r.get('nome')}
    ig = {r['aparelho'] for r in nomes if r.get('nome') and (nn(r['nome']) in nm or any(nn(r['nome'])[:9] == x[:9] for x in nm))} | meus
    add('contas', [len(ig)])
    for a in ig:
        o = dict(ap=hh(a)[:6], pagou=a in meus)
        for k, sql in dict(jog=f"SELECT {D('primeiro')} AS de, {D('ultimo')} AS ate, partidas AS n, maos FROM jogadores WHERE aparelho='@'", horas="SELECT GROUP_CONCAT(dia || ' ' || hora, ', ') AS h FROM acessos_hora WHERE aparelho='@'", plano=f"SELECT {D('ate')} AS ate FROM planos WHERE aparelho='@'", pres=f"SELECT * FROM presenca WHERE aparelho='@'", av="SELECT COUNT(*) AS n FROM avisos_id WHERE aparelho='@'", ped=f"SELECT produto, status, {D('criado_em')} AS em FROM pedidos WHERE aparelho='@' ORDER BY criado_em", msg=f"SELECT COUNT(*) AS n FROM suporte WHERE aparelho='@'").items():
            r = q(sql.replace('@', a)); o[k] = [{c: (hh(str(v))[:6] if c in ('aparelho', 'marca', 'ip', 'codigo') else v) for c, v in x.items()} for x in r]
        add('conta', [o])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
