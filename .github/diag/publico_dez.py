# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
add('escudos', q("SELECT t.nome, e.cor, e.simbolo, p.pontos FROM desafio_pontos p JOIN turmas t ON t.codigo = p.turma LEFT JOIN turma_escudo e ON e.turma = p.turma WHERE p.edicao = 2026 AND p.pontos > 0 ORDER BY p.pontos DESC LIMIT 6"))
add('inscritos', q("SELECT COUNT(*) AS n FROM avisos"))
add('fora do ranking entre os da campeã', q("SELECT name FROM sqlite_master WHERE type = 'table' AND (name LIKE '%fora%' OR name LIKE '%rank%')"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
