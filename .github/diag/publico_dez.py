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
z('rk', "SELECT periodo, COUNT(*) AS ap, SUM(jogadas) AS j, SUM(ganhas) AS g FROM ranking WHERE periodo LIKE 'S2026-12%' GROUP BY periodo")
z('calcada', "SELECT periodo, COUNT(*) AS ap, SUM(jogadas) AS j FROM calcada WHERE periodo LIKE 'S2026-12%' GROUP BY periodo")
z('lim', "SELECT dia, SUM(mesas) AS mesas, SUM(partidas) AS amigos, SUM(publicas) AS rap, COUNT(*) AS ap FROM limites WHERE dia >= '2026-12-21' GROUP BY dia")
z('off', "SELECT dia, SUM(n) AS n, COUNT(*) AS ap FROM offline_uso WHERE dia >= '2026-12-21' GROUP BY dia")
z('jh', "SELECT dia, SUM(online) AS on_, SUM(offline) AS off_, SUM(medidas) AS m, MAX(online_max) AS omax FROM jogo_hora GROUP BY dia")
z('pdtop', "SELECT dia, SUM(n) AS n, SUM(CASE WHEN n > 20 THEN n ELSE 0 END) AS n20, SUM(n > 20) AS ap20, MAX(n) AS mx, SUM(CASE WHEN EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = partidas_dia.aparelho AND p.ate > 1798084800000) THEN n ELSE 0 END) AS soc FROM partidas_dia WHERE dia >= '2026-12-21' GROUP BY dia")
z('esq', "SELECT name FROM sqlite_master WHERE type = 'table' AND (name LIKE '%dia%' OR name LIKE '%uso%' OR name LIKE 'jog%' OR name LIKE '%mesa%')")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
