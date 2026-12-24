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
# 23/12 21h22: o movimento caiu por causa das festas? separa quem ja jogava de quem e novo. So contas. So SELECT
T = "a.aparelho NOT LIKE 'teste-%'"
PR = "date((j.primeiro-14400000)/1000,'unixepoch')"
z('por semana: novos x antigos', f"SELECT s, MIN(dia) AS de, MAX(dia) AS ate, COUNT(DISTINCT aparelho) AS total, COUNT(DISTINCT CASE WHEN novo THEN aparelho END) AS novos, COUNT(DISTINCT CASE WHEN NOT novo THEN aparelho END) AS antigos FROM (SELECT a.dia, a.aparelho, CAST((julianday(a.dia) - julianday('2026-11-04')) / 7 AS INTEGER) AS s, {PR} >= date('2026-11-04', '+' || (7 * CAST((julianday(a.dia) - julianday('2026-11-04')) / 7 AS INTEGER)) || ' days') AND j.semente = 0 AS novo FROM acessos_hora a JOIN jogadores j ON j.aparelho = a.aparelho WHERE a.dia BETWEEN '2026-11-04' AND '2026-12-22' AND {T}) GROUP BY s ORDER BY s")
z('por dia: quem chegou ha 7 dias ou mais', f"SELECT a.dia, COUNT(DISTINCT a.aparelho) AS antigos, COUNT(DISTINCT CASE WHEN a.hora BETWEEN 19 AND 23 THEN a.aparelho END) AS de_noite, COUNT(DISTINCT CASE WHEN a.hora BETWEEN 8 AND 17 THEN a.aparelho END) AS de_dia FROM acessos_hora a JOIN jogadores j ON j.aparelho = a.aparelho WHERE a.dia BETWEEN '2026-11-25' AND '2026-12-22' AND {T} AND (julianday(a.dia) - julianday({PR}) >= 7 OR j.semente = 1) GROUP BY a.dia ORDER BY a.dia")
z('partidas de quem chegou ha 7 dias ou mais', f"SELECT a.dia, SUM(a.n) AS partidas, COUNT(DISTINCT a.aparelho) AS quem FROM partidas_dia a JOIN jogadores j ON j.aparelho = a.aparelho WHERE a.dia BETWEEN '2026-11-25' AND '2026-12-22' AND {T} AND (julianday(a.dia) - julianday({PR}) >= 7 OR j.semente = 1) GROUP BY a.dia ORDER BY a.dia")
z('hoje ate 21h: antigos, contra as quartas', f"SELECT a.dia, COUNT(DISTINCT a.aparelho) AS antigos FROM acessos_hora a JOIN jogadores j ON j.aparelho = a.aparelho WHERE a.hora <= 20 AND a.dia IN ('2026-12-02','2026-12-09','2026-12-16','2026-12-23') AND {T} AND (julianday(a.dia) - julianday({PR}) >= 7 OR j.semente = 1) GROUP BY a.dia ORDER BY a.dia")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
