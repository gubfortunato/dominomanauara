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

z('igual a de 15/12', "SELECT COUNT(DISTINCT r.aparelho) AS bateram, COUNT(DISTINCT CASE WHEN EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = r.aparelho AND x.status = 'pago' AND x.pago_em > r.em) THEN r.aparelho END) AS pagaram_depois, MIN(r.dia) de FROM limites_rede r WHERE r.dia >= '2026-12-01'")
z('quem nunca tinha pago', "SELECT r.dia, COUNT(DISTINCT r.aparelho) AS bateram, COUNT(DISTINCT CASE WHEN EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = r.aparelho AND x.status = 'pago' AND x.pago_em > r.em) THEN r.aparelho END) AS pagaram FROM limites_rede r WHERE NOT EXISTS (SELECT 1 FROM pedidos y WHERE y.aparelho = r.aparelho AND y.status = 'pago' AND y.pago_em <= r.em) GROUP BY r.dia")
z('socia', "SELECT substr(p.aparelho, 1, 6) ap, p.ate > 1798549200000 vale FROM planos p WHERE p.codigo = (SELECT codigo FROM planos WHERE substr(aparelho, 1, 6) IN ('e1d103', '9cee05') LIMIT 1)")

# rodada 1798550288.481641
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
