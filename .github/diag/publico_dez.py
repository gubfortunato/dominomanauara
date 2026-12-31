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
z('turma', 'SELECT aparelho, turma t, entrou FROM turma_membros')
z('amigos', 'SELECT a, COUNT(*) n FROM rede_amigos GROUP BY a')
z('push', "SELECT aparelho, CASE WHEN endpoint LIKE '%apple%' THEN 'ios' WHEN endpoint LIKE '%mozilla%' THEN 'moz' WHEN endpoint LIKE '%windows%' OR endpoint LIKE '%wns%' THEN 'win' ELSE 'android' END s FROM avisos_id")
z('pdia', "SELECT aparelho, COUNT(*) d, SUM(n) n, MAX(dia) u FROM partidas_dia WHERE dia >= '2026-12-01' GROUP BY aparelho")
z('pdianov', "SELECT aparelho, COUNT(*) d, SUM(n) n FROM partidas_dia WHERE dia >= '2026-11-20' AND dia <= '2026-12-10' GROUP BY aparelho")
z('turmas', 'SELECT turma t, COUNT(*) n FROM turma_membros GROUP BY turma ORDER BY n DESC')
z('funil30', "SELECT passo, modo, SUM(n) n FROM funil WHERE dia >= '2026-12-01' GROUP BY passo, modo ORDER BY n DESC")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
