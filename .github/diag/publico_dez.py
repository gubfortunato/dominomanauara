# 22/12: numeros do Desafio das Confrarias para planejar 2027 (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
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
H0 = "date((pago_em - 14400000) / 1000, 'unixepoch') = '2026-12-21'"


E = 2026
MB = "(SELECT turma, COUNT(*) AS n FROM turma_membros GROUP BY turma)"
SOC = f"EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = m.aparelho AND p.ate > {A})"
D = lambda k: f"date((strftime('%s','now') - 14400) - {k} * 86400, 'unixepoch')"
add('turmas por tamanho', q(f"SELECT CASE WHEN n = 1 THEN '1' WHEN n <= 3 THEN '2-3' WHEN n <= 6 THEN '4-6' WHEN n <= 10 THEN '7-10' WHEN n <= 20 THEN '11-20' ELSE '21+' END AS tam, COUNT(*) AS turmas, SUM(n) AS pessoas FROM {MB} GROUP BY tam"))
add('turmas criadas por mes', q("SELECT strftime('%Y-%m', (criada - 14400000)/1000, 'unixepoch') AS mes, COUNT(*) AS n FROM turmas GROUP BY mes"))
add('membros e socios', q(f"SELECT COUNT(*) AS membros, SUM({SOC}) AS socios FROM turma_membros m"))
add('socios no total', q(f"SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM turma_membros m WHERE m.aparelho = p.aparelho)) AS em_turma FROM planos p WHERE p.ate > {A}"))
add('quem pontuou', q(f"SELECT COUNT(DISTINCT turma) AS turmas, COUNT(DISTINCT aparelho) AS pessoas FROM desafio_membros WHERE edicao = {E} AND pontos > 0"))
add('pontos por posicao', q(f"SELECT ROW_NUMBER() OVER (ORDER BY d.pontos DESC) AS pos, d.pontos, (SELECT COUNT(*) FROM turma_membros m WHERE m.turma = d.turma) AS membros, (SELECT COUNT(*) FROM desafio_membros x WHERE x.edicao = d.edicao AND x.turma = d.turma AND x.pontos > 0) AS pontuaram, (SELECT MAX(pontos) FROM desafio_membros x WHERE x.edicao = d.edicao AND x.turma = d.turma) AS do_craque FROM desafio_pontos d WHERE d.edicao = {E} AND d.pontos > 0 ORDER BY d.pontos DESC LIMIT 15"))
add('total de pontos', q(f"SELECT COUNT(*) AS turmas, SUM(pontos) AS pontos FROM desafio_pontos WHERE edicao = {E} AND pontos > 0"))
add('confrontos por semana', q(f"SELECT strftime('%Y-%W', dia) AS semana, MIN(dia) AS de, SUM(n) AS vitorias, COUNT(DISTINCT vencedora) AS turmas_que_ganharam FROM desafio_jogos WHERE edicao = {E} GROUP BY semana ORDER BY semana"))
add('turmas que pontuaram por dia, media por semana', q(f"SELECT strftime('%Y-%W', dia) AS semana, ROUND(1.0 * COUNT(*) / COUNT(DISTINCT dia), 1) AS turmas_por_dia, SUM(pontos) AS pontos FROM desafio_dia WHERE edicao = {E} GROUP BY semana ORDER BY semana"))
add('dias ativos em 14 dias: em turma x fora', q(f"SELECT t.em, COUNT(*) AS pessoas, ROUND(AVG(t.dias), 1) AS dias_media FROM (SELECT a.aparelho, COUNT(DISTINCT a.dia) AS dias, EXISTS (SELECT 1 FROM turma_membros m WHERE m.aparelho = a.aparelho) AS em FROM acessos_hora a WHERE a.dia >= {D(14)} AND a.dia < {D(0)} AND a.aparelho NOT LIKE 'teste-%' GROUP BY a.aparelho) t GROUP BY t.em"))
add('so socios: em turma x fora', q(f"SELECT t.em, COUNT(*) AS pessoas, ROUND(AVG(t.dias), 1) AS dias_media FROM (SELECT p.aparelho, (SELECT COUNT(DISTINCT a.dia) FROM acessos_hora a WHERE a.aparelho = p.aparelho AND a.dia >= {D(14)} AND a.dia < {D(0)}) AS dias, EXISTS (SELECT 1 FROM turma_membros m WHERE m.aparelho = p.aparelho) AS em FROM planos p WHERE p.ate > {A}) t GROUP BY t.em"))
add('membros ativos por dia', q(f"SELECT a.dia, COUNT(DISTINCT a.aparelho) AS membros_no_app FROM acessos_hora a JOIN turma_membros m ON m.aparelho = a.aparelho WHERE a.dia >= {D(12)} GROUP BY a.dia ORDER BY a.dia"))
add('turmas com gente ativa em 7 dias', q(f"SELECT CASE WHEN n = 0 THEN '0' WHEN n = 1 THEN '1' WHEN n <= 3 THEN '2-3' WHEN n <= 6 THEN '4-6' ELSE '7+' END AS ativos, COUNT(*) AS turmas FROM (SELECT t.turma, (SELECT COUNT(DISTINCT m.aparelho) FROM turma_membros m JOIN acessos_hora a ON a.aparelho = m.aparelho AND a.dia >= {D(7)} WHERE m.turma = t.turma) AS n FROM {MB} t) GROUP BY ativos"))
add('viraram socios pela 1a vez depois de entrar na turma (desde 1/11)', q("SELECT COUNT(*) AS n FROM (SELECT m.aparelho, m.entrou, (SELECT MIN(pago_em) FROM pedidos p WHERE p.aparelho = m.aparelho AND p.status = 'pago') AS prim FROM turma_membros m) WHERE prim > entrou AND prim >= 1793505600000"))
add('primeira compra desde 1/11, todos', q("SELECT COUNT(*) AS n FROM (SELECT aparelho, MIN(pago_em) AS prim FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL GROUP BY aparelho) WHERE prim >= 1793505600000"))
add('dupla da mesma turma nas partidas: tabela', q("SELECT name FROM sqlite_master WHERE type='table' AND (name LIKE 'turma%' OR name LIKE 'desafio%')"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
