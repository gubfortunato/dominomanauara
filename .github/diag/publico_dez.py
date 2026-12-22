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


D = lambda k: f"date((strftime('%s','now') - 14400) - {k} * 86400, 'unixepoch')"
S7 = A - 7 * 86400000
add('pedidos por estado', q(f"SELECT CASE WHEN estado = 'aberto' AND em < {A} - 259200000 THEN 'venceu sem resposta' ELSE estado END AS e, COUNT(*) AS n, COUNT(DISTINCT aparelho) AS pessoas, ROUND(AVG(decidido - em) / 3600000.0, 1) AS horas FROM turma_pedidos GROUP BY e"))
add('pedidos por semana', q("SELECT strftime('%Y-%W', (em - 14400000)/1000, 'unixepoch') AS semana, COUNT(*) AS n, SUM(estado = 'aceito') AS aceitos FROM turma_pedidos GROUP BY semana ORDER BY semana"))
add('socios sem turma', q(f"SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM jogadores j WHERE j.aparelho = p.aparelho AND j.ultimo > {S7})) AS ativos7, SUM(EXISTS (SELECT 1 FROM avisos_id a WHERE a.aparelho = p.aparelho)) AS com_aviso FROM planos p WHERE p.ate > {A} AND p.aparelho NOT LIKE 'teste-%' AND NOT EXISTS (SELECT 1 FROM turma_membros m WHERE m.aparelho = p.aparelho)"))
add('turmas com vaga por ativos em 7 dias', q(f"SELECT n AS ativos7, COUNT(*) AS turmas FROM (SELECT t.codigo, (SELECT COUNT(*) FROM turma_membros m JOIN jogadores j ON j.aparelho = m.aparelho AND j.ultimo > {S7} WHERE m.turma = t.codigo) AS n, (SELECT COUNT(*) FROM turma_membros m WHERE m.turma = t.codigo) AS tam FROM turmas t) WHERE tam > 0 AND tam < 40 GROUP BY n ORDER BY n DESC"))
add('turmas com menor', q("SELECT COUNT(DISTINCT m.turma) AS n FROM turma_membros m JOIN jogadores_nome j ON j.aparelho = m.aparelho AND j.menor = 1"))
add('criador ainda na turma e ativo em 14 dias', q(f"SELECT COUNT(*) AS turmas, SUM(EXISTS (SELECT 1 FROM turma_membros m JOIN jogadores j ON j.aparelho = m.aparelho AND j.ultimo > {A} - 1209600000 WHERE m.turma = t.codigo AND m.aparelho = t.criador)) AS criador_ativo FROM turmas t WHERE EXISTS (SELECT 1 FROM turma_membros m WHERE m.turma = t.codigo)"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
