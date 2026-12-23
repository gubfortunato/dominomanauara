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
add('nps tudo', q("SELECT COUNT(*) n, SUM(nota>=9) prom, SUM(nota<=6) det, MIN(date(criado/1000-14400,'unixepoch')) de, MAX(date(criado/1000-14400,'unixepoch')) ate FROM nps"))
add('nps por classe', q("SELECT classe, COUNT(*) n, MIN(nota) mi, MAX(nota) ma FROM nps GROUP BY classe"))
add('media 7 dias completos', q("SELECT ROUND(AVG(n),1) aparelhos_dia FROM (SELECT dia, COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia BETWEEN '2026-12-15' AND '2026-12-21' GROUP BY dia)"))
add('terminaram por dia, media', q("SELECT ROUND(AVG(n),1) m FROM (SELECT dia, COUNT(DISTINCT aparelho) n FROM partidas_dia WHERE dia BETWEEN '2026-12-15' AND '2026-12-21' GROUP BY dia)"))
add('partidas por dia, media', q("SELECT ROUND(AVG(partidas),1) m FROM vivo_dia WHERE dia BETWEEN '2026-12-15' AND '2026-12-21'"))
add('aparelhos em 30 dias (acessos)', q("SELECT COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia >= '2026-11-23'"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
