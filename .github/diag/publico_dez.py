# 22/12: conferir as reguas do painel da auditoria das 21h (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
M = "date((%s - 14400000) / 1000, 'unixepoch')"
P = M % 'pago_em'
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
add('aparelhos por dia desde 03/11', q("SELECT dia, COUNT(DISTINCT aparelho) n FROM acessos_hora GROUP BY dia ORDER BY dia"))
add('novos por dia', q(f"SELECT {M % 'primeiro'} dia, COUNT(*) n, SUM(jogou) jogaram FROM jogadores WHERE semente=0 AND {M % 'primeiro'} >= '2026-11-03' GROUP BY 1 ORDER BY 1"))
add('partidas por dia desde novembro', q("SELECT dia, partidas FROM vivo_dia WHERE dia >= '2026-11-01' ORDER BY dia"))
add('aparelhos nov 3-22 x dez 3-22', q("SELECT COUNT(DISTINCT CASE WHEN dia BETWEEN '2026-11-03' AND '2026-11-22' THEN aparelho END) nov, COUNT(DISTINCT CASE WHEN dia BETWEEN '2026-12-03' AND '2026-12-22' THEN aparelho END) dez FROM acessos_hora"))
add('total que ja abriu / jogou', q("SELECT COUNT(*) abriram, SUM(jogou) jogaram, SUM(semente=0) contados FROM jogadores"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
