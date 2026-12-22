# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
add('campeã', q("SELECT c.edicao, c.pontos, datetime((c.fechada_em - 14400000) / 1000, 'unixepoch') AS fechou, t.nome, t.titulos, (SELECT COUNT(*) FROM turma_membros m WHERE m.turma = c.turma) AS membros, (SELECT COUNT(*) FROM desafio_campeas_membros x WHERE x.edicao = c.edicao) AS com_selo FROM desafio_campeas c LEFT JOIN turmas t ON t.codigo = c.turma"))
add('placar final', q("SELECT t.nome, p.pontos, (SELECT COUNT(*) FROM turma_membros m WHERE m.turma = p.turma) AS membros FROM desafio_pontos p JOIN turmas t ON t.codigo = p.turma WHERE p.edicao = 2026 AND p.pontos > 0 ORDER BY p.pontos DESC, p.ultimo LIMIT 10"))
add('números', q("SELECT (SELECT COUNT(*) FROM desafio_pontos WHERE edicao = 2026 AND pontos > 0) AS turmas_que_pontuaram, (SELECT SUM(pontos) FROM desafio_pontos WHERE edicao = 2026) AS pontos, (SELECT SUM(n) FROM desafio_jogos WHERE edicao = 2026) AS vitorias, (SELECT COUNT(*) FROM desafio_membros WHERE edicao = 2026 AND pontos > 0) AS pessoas_que_pontuaram"))
add('craques da campeã', q("SELECT m.pontos, tm.nome FROM desafio_membros m LEFT JOIN turma_membros tm ON tm.aparelho = m.aparelho WHERE m.edicao = 2026 AND m.turma = (SELECT turma FROM desafio_campeas WHERE edicao = 2026) ORDER BY m.pontos DESC LIMIT 6"))
add('caixa de avisos desde 20/12', q("SELECT substr(chave, 1, 60) AS chave, titulo, texto, datetime((em - 14400000) / 1000, 'unixepoch') AS em FROM caixa WHERE em > 1797739200000 AND (texto LIKE '%onfraria%' OR titulo LIKE '%onfraria%' OR texto LIKE '%Turma%') ORDER BY em DESC LIMIT 8"))
add('membros da campeã: quantos abriram o jogo desde 21/12', q("SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = m.aparelho)) AS com_aviso, SUM(EXISTS (SELECT 1 FROM pessoa_dia d WHERE d.aparelho = m.aparelho AND d.dia >= '2026-12-21')) AS abriram FROM desafio_campeas_membros m WHERE m.edicao = 2026"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
