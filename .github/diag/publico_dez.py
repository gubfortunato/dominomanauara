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

# 29/12 (pedido do dono): numeros da pagina para empresas. Só SELECT, só totais
T = "aparelho NOT LIKE 'teste-%'"
z('aparelhos por dia', "SELECT dia, COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia BETWEEN '2026-12-08' AND '2026-12-28' GROUP BY dia ORDER BY dia")
z('conferencia da conta antiga', "SELECT ROUND(AVG(n),1) m FROM (SELECT dia, COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia BETWEEN '2026-12-15' AND '2026-12-21' GROUP BY dia)")
z('media 22 a 28', "SELECT ROUND(AVG(n),1) m FROM (SELECT dia, COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia BETWEEN '2026-12-22' AND '2026-12-28' GROUP BY dia)")
z('mes 29/11 a 28/12', f"SELECT COUNT(DISTINCT aparelho) n, COUNT(DISTINCT CASE WHEN {T} THEN aparelho END) sem_teste FROM acessos_hora WHERE dia BETWEEN '2026-11-29' AND '2026-12-28'")
z('mes antigo 23/11 a 22/12', "SELECT COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia BETWEEN '2026-11-23' AND '2026-12-22'")
z('partidas por dia', "SELECT dia, SUM(n) n, COUNT(DISTINCT aparelho) quem FROM partidas_dia WHERE dia BETWEEN '2026-12-08' AND '2026-12-28' GROUP BY dia ORDER BY dia")
z('partidas medias', "SELECT (SELECT ROUND(AVG(n),1) FROM (SELECT SUM(n) n FROM partidas_dia WHERE dia BETWEEN '2026-12-15' AND '2026-12-21' GROUP BY dia)) antes, (SELECT ROUND(AVG(n),1) FROM (SELECT SUM(n) n FROM partidas_dia WHERE dia BETWEEN '2026-12-22' AND '2026-12-28' GROUP BY dia)) agora, (SELECT ROUND(AVG(n),1) FROM (SELECT SUM(n) n FROM partidas_dia WHERE dia BETWEEN '2026-11-03' AND '2026-11-09' GROUP BY dia)) nov")
z('terminaram em 30 dias', "SELECT COUNT(DISTINCT aparelho) n FROM partidas_dia WHERE dia BETWEEN '2026-11-29' AND '2026-12-28'")
z('nps', "SELECT COUNT(*) n, SUM(nota>=9) prom, SUM(nota BETWEEN 7 AND 8) neu, SUM(nota<=6) det, ROUND(100.0*(SUM(nota>=9)-SUM(nota<=6))/COUNT(*),1) nps, SUM(status='teste') testes FROM nps")
z('nps ate 22', "SELECT COUNT(*) n, ROUND(100.0*(SUM(nota>=9)-SUM(nota<=6))/COUNT(*),1) nps FROM nps WHERE criado < 1797998400000 AND (status IS NULL OR status != 'teste')")
z('nps por semana', "SELECT CASE WHEN criado < 1797393600000 THEN 'ate 15/12' WHEN criado < 1797998400000 THEN '16-22' ELSE '23-29' END p, COUNT(*) n, ROUND(100.0*(SUM(nota>=9)-SUM(nota<=6))/COUNT(*),1) nps FROM nps WHERE status IS NULL OR status != 'teste' GROUP BY p")
z('mesa fixa', "SELECT 1 AS nada")
add('hora', [int((time.time() * 1000 - 14400000) / 1000 % 86400 / 60)])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
# rodada 1798560438
