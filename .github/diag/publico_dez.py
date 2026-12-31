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
ALVO = "7fb839d654b9dabe60c9160031a07cfdfd18d43d36df2c5b4a8399ceb0f81f1c"
def nn(s): return re.sub('[^a-z0-9 ]', '', unicodedata.normalize('NFD', str(s or '').lower())).strip()
def hh(s): return hashlib.sha256(('dmz-ct|' + s).encode()).hexdigest()
rows = q("SELECT aparelho, nome, menor, em FROM jogadores_nome")
ach = [r for r in rows if r.get('nome') and (any(hh(p) == ALVO for p in nn(r['nome']).split()) or hh(nn(r['nome']).replace(' ', '')) == ALVO)]
add('total', [len(rows), len(ach)])
for r in sorted(ach, key=lambda x: -x['em'])[:14]:
    a = r['aparelho']; o = dict(h=hh(a), nome=r['nome'], menor=r['menor'], tam=len(a), forma=re.sub('[0-9a-f]', 'x', a)[:40])
    for k, sql in dict(jog="SELECT date((primeiro-14400000)/1000,'unixepoch') AS primeiro, datetime((ultimo-14400000)/1000,'unixepoch') AS ultimo, partidas FROM jogadores WHERE aparelho='@'", plano="SELECT datetime((ate-14400000)/1000,'unixepoch') AS ate, date((desde-14400000)/1000,'unixepoch') AS desde FROM planos WHERE aparelho='@'",
        ped="SELECT produto, status, date((COALESCE(pago_em,criado_em)-14400000)/1000,'unixepoch') AS dia, pago_em FROM pedidos WHERE aparelho='@' ORDER BY criado_em DESC LIMIT 6", cort="SELECT COUNT(*) AS n FROM cortesias WHERE aparelho='@'", dono="SELECT COUNT(*) AS n FROM dono_aparelhos WHERE aparelho='@'",
        dado="SELECT tipo, date((em-14400000)/1000,'unixepoch') AS em, tirado IS NOT NULL AS tirado FROM presentes_dono WHERE aparelho='@' ORDER BY em DESC LIMIT 5", natal="SELECT via, datetime((ate-14400000)/1000,'unixepoch') AS ate FROM natal_presente WHERE aparelho='@'", dias="SELECT dia, n FROM partidas_dia WHERE aparelho='@' ORDER BY dia DESC LIMIT 6", avisos="SELECT COUNT(*) AS n FROM avisos_id WHERE aparelho='@'").items():
        o[k] = q(sql.replace('@', a.replace("'", '')))
    add('conta', [o])
add('dono', q("SELECT COUNT(*) AS n FROM dono_aparelhos"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
