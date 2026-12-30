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

z('tabelas', "SELECT name FROM sqlite_master WHERE name LIKE 'carnaval%' ORDER BY name")
z('linhas', "SELECT (SELECT COUNT(*) FROM carnaval_sem) sem, (SELECT COUNT(*) FROM carnaval_conf) conf, (SELECT COUNT(*) FROM carnaval_vit) vit")
z('turmas de 2+', "SELECT COUNT(*) n FROM (SELECT m.turma FROM partidas_dia p JOIN turma_membros m ON m.aparelho = p.aparelho WHERE p.dia >= '2026-12-16' GROUP BY m.turma HAVING COUNT(DISTINCT m.aparelho) >= 2)")
z('presenca agora', "SELECT COUNT(*) n FROM presenca WHERE em > (strftime('%s','now')-120)*1000")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
