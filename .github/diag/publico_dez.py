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
# 23/12: proposta para anunciantes: o jogo cresceu? So contas. So SELECT
T = "aparelho NOT LIKE 'teste-%'"
DP = "date((primeiro-14400000)/1000,'unixepoch')"
z('aparelhos por dia desde o comeco', f"SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia < '2026-11-24' AND {T} GROUP BY dia ORDER BY dia")
z('total que ja abriu', f"SELECT COUNT(*) AS total, SUM(semente = 0) AS desde_a_contagem, SUM(semente = 1) AS antes, MIN({DP}) AS primeiro FROM jogadores WHERE {T}")
z('novos por dia desde 03/11', f"SELECT {DP} AS dia, COUNT(*) AS n FROM jogadores WHERE semente = 0 AND {T} AND {DP} BETWEEN '2026-11-03' AND '2026-12-22' GROUP BY 1 ORDER BY 1")
z('semanas', f"SELECT CAST((julianday(dia) - julianday('2026-11-04')) / 7 AS INTEGER) AS s, MIN(dia) AS de, MAX(dia) AS ate, COUNT(DISTINCT aparelho) AS aparelhos FROM acessos_hora WHERE dia BETWEEN '2026-11-04' AND '2026-12-22' AND {T} GROUP BY s ORDER BY s")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
