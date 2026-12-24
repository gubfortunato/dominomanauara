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
# 23/12 21h: Quarta dos Amigos ate agora. So contas. So SELECT
z('duplas da quarta', "SELECT dia, COUNT(*) AS duplas, SUM(partidas) AS partidas_somadas FROM quarta_duplas WHERE dia >= '2026-12-02' GROUP BY dia ORDER BY dia")
z('mesas com amigos criadas entre 20h e 21h15', "SELECT date((criado_em-14400000)/1000,'unixepoch') AS dia, COUNT(*) AS n FROM mesas_criadas WHERE criado_em >= 1796169600000 AND time((criado_em-14400000)/1000,'unixepoch') BETWEEN '20:00:00' AND '21:15:00' AND strftime('%w',(criado_em-14400000)/1000,'unixepoch') = '3' GROUP BY 1 ORDER BY 1")
z('agora', "SELECT datetime('now','-4 hours') AS manaus")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
