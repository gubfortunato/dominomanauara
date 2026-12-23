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
# 23/12: numeros da proposta para anunciantes. So contas, sem aparelho nem nome. So SELECT
T = "aparelho NOT LIKE 'teste-%'"
z('por dia', f"SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia BETWEEN '2026-11-23' AND '2026-12-22' AND {T} GROUP BY dia ORDER BY dia")
z('semana', f"SELECT COUNT(DISTINCT aparelho) AS semana FROM acessos_hora WHERE dia BETWEEN '2026-12-16' AND '2026-12-22' AND {T}")
z('semana 14 a 20', f"SELECT COUNT(DISTINCT aparelho) AS semana, (SELECT COUNT(*) FROM (SELECT DISTINCT dia, aparelho FROM acessos_hora WHERE dia BETWEEN '2026-12-14' AND '2026-12-20' AND {T})) AS soma_dos_dias FROM acessos_hora WHERE dia BETWEEN '2026-12-14' AND '2026-12-20' AND {T}")
z('mes', f"SELECT COUNT(DISTINCT aparelho) AS mes FROM acessos_hora WHERE dia BETWEEN '2026-11-23' AND '2026-12-22' AND {T}")
z('mes sem dono', f"SELECT COUNT(DISTINCT aparelho) AS mes FROM acessos_hora WHERE dia BETWEEN '2026-11-23' AND '2026-12-22' AND {FORA}")
z('partidas por dia', "SELECT dia, SUM(n) AS n, COUNT(DISTINCT aparelho) AS quem FROM partidas_dia WHERE dia BETWEEN '2026-12-09' AND '2026-12-22' GROUP BY dia ORDER BY dia")
z('terminaram em 30 dias', "SELECT COUNT(DISTINCT aparelho) AS n FROM partidas_dia WHERE dia BETWEEN '2026-11-23' AND '2026-12-22'")
z('horas', f"SELECT hora, COUNT(*) AS n FROM acessos_hora WHERE dia BETWEEN '2026-12-16' AND '2026-12-22' AND {T} GROUP BY hora ORDER BY hora")
z('dias na semana', f"SELECT d, COUNT(*) AS n FROM (SELECT aparelho, COUNT(DISTINCT dia) AS d FROM acessos_hora WHERE dia BETWEEN '2026-12-16' AND '2026-12-22' AND {T} GROUP BY aparelho) GROUP BY d ORDER BY d")
z('dias no mes', f"SELECT CASE WHEN d >= 20 THEN '20+' WHEN d >= 10 THEN '10 a 19' WHEN d >= 5 THEN '5 a 9' WHEN d >= 2 THEN '2 a 4' ELSE '1' END AS faixa, COUNT(*) AS n, SUM(d) AS presencas FROM (SELECT aparelho, COUNT(DISTINCT dia) AS d FROM acessos_hora WHERE dia BETWEEN '2026-11-23' AND '2026-12-22' AND {T} GROUP BY aparelho) GROUP BY faixa")
z('voltou de uma semana para outra', f"SELECT COUNT(*) AS antes, SUM(CASE WHEN aparelho IN (SELECT aparelho FROM acessos_hora WHERE dia BETWEEN '2026-12-16' AND '2026-12-22') THEN 1 ELSE 0 END) AS voltou FROM (SELECT DISTINCT aparelho FROM acessos_hora WHERE dia BETWEEN '2026-12-09' AND '2026-12-15' AND {T})")
z('novos por semana', f"SELECT CASE WHEN date((primeiro-14400000)/1000,'unixepoch') >= '2026-12-16' THEN 's0' WHEN date((primeiro-14400000)/1000,'unixepoch') >= '2026-12-09' THEN 's1' WHEN date((primeiro-14400000)/1000,'unixepoch') >= '2026-12-02' THEN 's2' ELSE 's3' END AS s, COUNT(*) AS n FROM jogadores WHERE date((primeiro-14400000)/1000,'unixepoch') BETWEEN '2026-11-25' AND '2026-12-22' AND {T} GROUP BY s ORDER BY s")
z('nps', "SELECT CASE WHEN nota >= 9 THEN 'p' WHEN nota <= 6 THEN 'd' ELSE 'n' END AS c, COUNT(*) AS n FROM nps WHERE status IS NULL OR status != 'teste' GROUP BY c")
z('menores entre os ativos do mes', f"SELECT COUNT(*) AS com_nome, SUM(CASE WHEN menor = 1 THEN 1 ELSE 0 END) AS menores FROM jogadores_nome WHERE aparelho IN (SELECT aparelho FROM acessos_hora WHERE dia BETWEEN '2026-11-23' AND '2026-12-22')")
z('anuncios: aparicoes', "SELECT dia, patro, espaco, vistas, cliques FROM patro_contagem WHERE dia >= '2026-12-20' ORDER BY dia, patro, espaco")
z('patrocinadores no painel', "SELECT COUNT(*) AS n, SUM(ativo) AS ativos FROM patrocinadores")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
