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
# 23/12 21h25: "o jogo encheu mais, mas o ranking nao andou". So contas. So SELECT
z('agora', "SELECT datetime('now','-4 hours') AS manaus")
z('no app agora, por tela e modo', "SELECT modo, tela, COUNT(*) AS n FROM presenca WHERE visto_em > (strftime('%s','now') * 1000 - 150000) AND aparelho NOT LIKE 'teste-%' GROUP BY modo, tela ORDER BY n DESC")
z('ranking por vitorias: linhas da semana mexidas por hora, hoje', "SELECT strftime('%H',(atualizado-14400000)/1000,'unixepoch') AS h, COUNT(*) AS aparelhos FROM ranking WHERE periodo LIKE 'S%' AND date((atualizado-14400000)/1000,'unixepoch') = '2026-12-23' GROUP BY h ORDER BY h")
z('ultima mexida em cada tabela', "SELECT (SELECT datetime((MAX(atualizado)-14400000)/1000,'unixepoch') FROM ranking) AS ranking")
z('tabelas com ranking ou pontos', "SELECT name FROM sqlite_master WHERE type='table' AND (name LIKE '%rank%' OR name LIKE '%ponto%' OR name LIKE 'rk%' OR name LIKE '%quarta%')")
z('quarta: duplas de hoje', "SELECT COUNT(*) AS duplas, SUM(partidas) AS partidas, SUM(vitorias) AS vitorias, datetime((MAX(em)-14400000)/1000,'unixepoch') AS ultima FROM quarta_duplas WHERE dia = '2026-12-23'")
z('mesas com amigos por meia hora', "SELECT strftime('%H',(criado_em-14400000)/1000,'unixepoch') || CASE WHEN strftime('%M',(criado_em-14400000)/1000,'unixepoch') >= '30' THEN ':30' ELSE ':00' END AS h, COUNT(*) AS n FROM mesas_criadas WHERE date((criado_em-14400000)/1000,'unixepoch') = '2026-12-23' AND strftime('%H',(criado_em-14400000)/1000,'unixepoch') >= '18' GROUP BY h ORDER BY h")
z('encontros online por hora hoje', "SELECT strftime('%H',(em-14400000)/1000,'unixepoch') AS h, COUNT(*) AS pares FROM rede_encontros WHERE date((em-14400000)/1000,'unixepoch') = '2026-12-23' GROUP BY h ORDER BY h")
z('partidas de hoje', "SELECT dia, partidas FROM vivo_dia WHERE dia >= '2026-12-22'")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
