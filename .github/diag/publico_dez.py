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
# 23/12: proposta para anunciantes, 2a conferencia. So contas. So SELECT
z('partidas, cada uma uma vez', "SELECT dia, partidas FROM vivo_dia WHERE dia BETWEEN '2026-11-03' AND '2026-12-22' ORDER BY dia")
z('nps por situacao', "SELECT COALESCE(status, 'sem') AS s, SUM(nota >= 9) AS p, SUM(nota BETWEEN 7 AND 8) AS n, SUM(nota <= 6) AS d, COUNT(*) AS t FROM nps GROUP BY s")
z('novos 16 a 22', "SELECT SUM(semente = 0) AS sem_semente, COUNT(*) AS todos FROM jogadores WHERE date((primeiro-14400000)/1000,'unixepoch') BETWEEN '2026-12-16' AND '2026-12-22'")
z('hora mais vazia', "SELECT hora, MIN(n) AS menor FROM (SELECT dia, hora, COUNT(*) AS n FROM acessos_hora WHERE dia BETWEEN '2026-12-16' AND '2026-12-22' GROUP BY dia, hora) GROUP BY hora ORDER BY hora")
z('aparicoes por dia', "SELECT dia, espaco, SUM(vistas) AS v, SUM(cliques) AS c FROM patro_contagem GROUP BY dia, espaco ORDER BY dia, espaco")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
