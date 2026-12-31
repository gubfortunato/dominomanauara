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

import re, unicodedata
from collections import Counter
def nn(s): return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', str(s or '').lower()))
now = int(time.time()) - 14400; dia = time.strftime('%Y-%m-%d', time.gmtime(now)); hora = int(time.strftime('%H', time.gmtime(now))); ont = time.strftime('%Y-%m-%d', time.gmtime(now - 86400))
W = f"(a.dia = '{dia}' OR (a.dia = '{ont}' AND a.hora > {hora})) AND a.aparelho NOT LIKE 'teste-%'"
r = q(f"SELECT DISTINCT a.aparelho AS ap, n.nome AS nome, n.menor AS menor, (SELECT 1 FROM jogadores j WHERE j.aparelho = a.aparelho AND j.partidas > 0) AS ja, (SELECT SUM(p.n) FROM partidas_dia p WHERE p.aparelho = a.aparelho AND p.dia IN ('{dia}','{ont}')) AS pt, (SELECT 1 FROM planos s WHERE s.aparelho = a.aparelho AND s.ate > {A}) AS soc, (SELECT 1 FROM dono_aparelhos d WHERE d.aparelho = a.aparelho) AS dono, (SELECT primeiro FROM jogadores j WHERE j.aparelho = a.aparelho) AS pri FROM acessos_hora a LEFT JOIN jogadores_nome n ON n.aparelho = a.aparelho WHERE {W}")
add('linhas', [len(r)])
if r and 'erro' not in r[0]:
    c = Counter(nn(x['nome']) for x in r if x['nome']); rep = {k: v for k, v in c.items() if v > 1}
    add('conta', dict(aparelhos=len(r), sem_apelido=sum(not x['nome'] for x in r), apelidos=len(c), apelidos_repetidos=len(rep), aparelhos_a_mais=sum(v - 1 for v in rep.values()), repetidos_longos=sum(v - 1 for k, v in rep.items() if len(k) >= 8), jogou_ontem_ou_hoje=sum(1 for x in r if x['pt']), socios=sum(1 for x in r if x['soc']), dono=sum(1 for x in r if x['dono']), novos24=sum(1 for x in r if x['pri'] and x['pri'] > A - 86400000), menores=sum(1 for x in r if x['menor'] == 1)))
else: add('erro', r[:1])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
