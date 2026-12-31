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
# 31/12 (pedido do dono): os vencedores de 2026. So SELECT
z('campeoes', "SELECT tipo, periodo, nome, pontos, substr(aparelho,1,4) AS a FROM campeoes ORDER BY tipo, periodo")
z('copa', "SELECT edicao, n, pos, nome, pontos FROM copa_premios WHERE pos <= 3 ORDER BY n, pos")
z('sabado', "SELECT dia, nome, pontos, substr(aparelho,1,4) AS a FROM sabado_campeao ORDER BY dia")
z('desafio', "SELECT c.edicao, c.pontos, t.nome FROM desafio_campeas c LEFT JOIN turmas t ON t.codigo = c.turma")
z('ano', "SELECT nome, SUM(pontos) AS pts, SUM(ganhas) AS g, SUM(jogadas) AS j, substr(aparelho,1,4) AS a, (SELECT MAX(ate) FROM planos p WHERE p.aparelho = r.aparelho) AS ate FROM calcada r WHERE periodo IN ('M2026-11','M2026-12') AND pontos > 0 AND NOT EXISTS (SELECT 1 FROM ranking_fora f WHERE f.aparelho = r.aparelho) AND NOT EXISTS (SELECT 1 FROM bloqueios b WHERE b.aparelho = r.aparelho) GROUP BY aparelho ORDER BY pts DESC LIMIT 15")
z('dez', "SELECT nome, pontos, ganhas, jogadas, substr(aparelho,1,4) AS a, (SELECT MAX(ate) FROM planos p WHERE p.aparelho = r.aparelho) AS ate FROM calcada r WHERE periodo = 'M2026-12' AND pontos > 0 AND NOT EXISTS (SELECT 1 FROM ranking_fora f WHERE f.aparelho = r.aparelho) AND NOT EXISTS (SELECT 1 FROM bloqueios b WHERE b.aparelho = r.aparelho) ORDER BY pontos DESC LIMIT 6")
z('total', "SELECT COUNT(DISTINCT aparelho) AS n, SUM(jogadas) AS j FROM calcada WHERE periodo IN ('M2026-11','M2026-12')")
z('periodos', "SELECT periodo, COUNT(*) AS n, SUM(pontos) AS p FROM calcada GROUP BY periodo")
z('sxq', "SELECT * FROM sexta_placar LIMIT 1")
z('qd', "SELECT * FROM quinta_duplas LIMIT 1")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
