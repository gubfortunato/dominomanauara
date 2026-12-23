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
# 23/12 (dono: "Vamos estruturar somente o social no jogo"): quem se encontra na mesa. So contas; sem apelido nem aparelho. So SELECT
T="a NOT LIKE 'teste-%' AND b NOT LIKE 'teste-%'"
z('pares: janela', "SELECT MIN(dia) AS de, MAX(dia) AS ate, COUNT(*) AS linhas FROM calcada_par")
z('pares por dia', f"SELECT dia, COUNT(*) AS pares, SUM(n) AS partidas FROM calcada_par WHERE {T} GROUP BY dia ORDER BY dia DESC LIMIT 10")
z('aparelhos por dia em par', "SELECT dia, COUNT(DISTINCT x) AS n FROM (SELECT dia, a AS x FROM calcada_par UNION ALL SELECT dia, b FROM calcada_par) GROUP BY dia ORDER BY dia DESC LIMIT 10")
z('pares em dias diferentes', f"SELECT dias, COUNT(*) AS pares FROM (SELECT a, b, COUNT(DISTINCT dia) AS dias FROM calcada_par WHERE {T} GROUP BY a, b) GROUP BY dias ORDER BY dias")
z('quem tem pelo menos 1 par repetido', f"SELECT COUNT(DISTINCT x) AS n FROM (SELECT a AS x FROM (SELECT a, b FROM calcada_par WHERE {T} GROUP BY a, b HAVING COUNT(DISTINCT dia) >= 2) UNION SELECT b FROM (SELECT a, b FROM calcada_par WHERE {T} GROUP BY a, b HAVING COUNT(DISTINCT dia) >= 2))")
z('todos que ja formaram par', "SELECT COUNT(DISTINCT x) AS n FROM (SELECT a AS x FROM calcada_par UNION SELECT b FROM calcada_par)")
z('partidas dia', "SELECT * FROM partidas_dia ORDER BY dia DESC LIMIT 8")
z('avisos ligados nos ativos 7d', f"SELECT COUNT(DISTINCT j.aparelho) AS n FROM jogadores j JOIN avisos_id i ON i.aparelho=j.aparelho WHERE j.ultimo > {A-7*86400000}")
z('mesas com amigos criadas', f"SELECT {M % 'criada'} AS dia, COUNT(*) AS n FROM mesas_criadas GROUP BY dia ORDER BY dia DESC LIMIT 8")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
