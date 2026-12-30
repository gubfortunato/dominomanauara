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

z('aparelhos por dia', "SELECT dia, COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia BETWEEN '2026-12-20' AND '2026-12-30' GROUP BY dia ORDER BY dia")
z('medias aparelhos', "SELECT (SELECT ROUND(AVG(n),1) FROM (SELECT COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia BETWEEN '2026-12-22' AND '2026-12-28' GROUP BY dia)) m22_28, (SELECT ROUND(AVG(n),1) FROM (SELECT COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia BETWEEN '2026-12-23' AND '2026-12-29' GROUP BY dia)) m23_29")
z('mes 30/11 a 29/12', f"SELECT COUNT(DISTINCT aparelho) n, COUNT(DISTINCT CASE WHEN {T} THEN aparelho END) sem_teste FROM acessos_hora WHERE dia BETWEEN '2026-11-30' AND '2026-12-29'")
z('mes 29/11 a 28/12', "SELECT COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia BETWEEN '2026-11-29' AND '2026-12-28'")
z('vivo_dia', "SELECT dia, partidas FROM vivo_dia WHERE dia >= '2026-12-20' ORDER BY dia")
z('medias partidas', "SELECT (SELECT ROUND(AVG(partidas),1) FROM vivo_dia WHERE dia BETWEEN '2026-12-22' AND '2026-12-28') m22_28, (SELECT ROUND(AVG(partidas),1) FROM vivo_dia WHERE dia BETWEEN '2026-12-23' AND '2026-12-29') m23_29, (SELECT ROUND(AVG(partidas),1) FROM vivo_dia WHERE dia BETWEEN '2026-11-03' AND '2026-11-09') nov")
z('nps', "SELECT COUNT(*) n, SUM(nota>=9) prom, SUM(nota BETWEEN 7 AND 8) neu, SUM(nota<=6) det, ROUND(100.0*(SUM(nota>=9)-SUM(nota<=6))/COUNT(*),1) nps, SUM(status='teste') testes FROM nps")
z('patro tabelas', "SELECT name, sql FROM sqlite_master WHERE name LIKE '%patro%' OR name LIKE '%anunc%'")
add('hora', [int((time.time() * 1000 - 14400000) / 1000 % 86400 / 60)])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
