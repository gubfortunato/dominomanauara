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
# 23/12: onde param os aparelhos que chegam pelo Instagram. So contas. So SELECT
z('funil base 16 a 22', "SELECT modo, passo, SUM(n) AS n FROM funil_uso WHERE dia BETWEEN '2026-12-16' AND '2026-12-22' GROUP BY modo, passo ORDER BY modo, n DESC")
z('funil hoje', "SELECT modo, passo, SUM(n) AS n FROM funil_uso WHERE dia = '2026-12-23' GROUP BY modo, passo ORDER BY modo, n DESC")
z('novos de hoje por hora', "SELECT strftime('%H',(primeiro-14400000)/1000,'unixepoch') AS h, COUNT(*) AS n, SUM(jogou > 0) AS jogou, SUM(partidas > 0) AS terminou, SUM(ultimo - primeiro < 60000) AS menos_1min, SUM(ultimo - primeiro BETWEEN 60000 AND 300000) AS de_1_a_5, SUM(ultimo - primeiro > 300000) AS mais_5 FROM jogadores WHERE semente = 0 AND aparelho NOT LIKE 'teste-%' AND date((primeiro-14400000)/1000,'unixepoch') = '2026-12-23' GROUP BY h ORDER BY h")
z('novos: tempo no 1o dia', "SELECT CASE WHEN date((primeiro-14400000)/1000,'unixepoch') = '2026-12-23' THEN 'hoje' ELSE 'base' END AS q, COUNT(*) AS n, SUM(jogou > 0) AS jogou, SUM(ultimo - primeiro < 60000) AS menos_1min, SUM(ultimo - primeiro BETWEEN 60000 AND 300000) AS de_1_a_5 FROM jogadores WHERE semente = 0 AND aparelho NOT LIKE 'teste-%' AND date((primeiro-14400000)/1000,'unixepoch') BETWEEN '2026-12-16' AND '2026-12-23' GROUP BY q")
z('com nome (fez o perfil)', "SELECT CASE WHEN date((j.primeiro-14400000)/1000,'unixepoch') = '2026-12-23' THEN 'hoje' ELSE 'base' END AS q, COUNT(*) AS n, SUM(n.nome IS NOT NULL AND n.nome <> '') AS com_nome FROM jogadores j LEFT JOIN jogadores_nome n ON n.aparelho = j.aparelho WHERE j.semente = 0 AND j.aparelho NOT LIKE 'teste-%' AND date((j.primeiro-14400000)/1000,'unixepoch') BETWEEN '2026-12-16' AND '2026-12-23' GROUP BY q")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
