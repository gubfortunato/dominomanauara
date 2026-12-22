# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
PAR = "(SELECT DISTINCT a.nome AS nome, a.marca AS marca, a.aparelho AS velho, b.aparelho AS novo, ja.ultimo AS vult, jb.primeiro AS npri FROM pessoa_dia a JOIN pessoa_dia b ON b.nome = a.nome AND b.marca = a.marca AND b.aparelho <> a.aparelho JOIN jogadores ja ON ja.aparelho = a.aparelho JOIN jogadores jb ON jb.aparelho = b.aparelho WHERE jb.primeiro > ja.primeiro)"
add('refeitos por apelido (3 dias)', q("SELECT nome, COUNT(DISTINCT novo) AS novos FROM %s WHERE npri > %d AND vult <= npri + 600000 GROUP BY nome ORDER BY novos DESC LIMIT 12" % (PAR, A - 3 * 86400000)))
add('aparelhos novos com apelido DMADM ou João Pedro, por dia', q("SELECT date((j.primeiro - 14400000) / 1000, 'unixepoch') AS dia, n.nome, COUNT(*) AS aparelhos FROM jogadores j JOIN jogadores_nome n ON n.aparelho = j.aparelho WHERE lower(n.nome) IN ('dmadm', 'joão pedro', 'joao pedro') AND j.primeiro > %d GROUP BY dia, n.nome ORDER BY dia" % (A - 14 * 86400000)))
add('revanche: status das mensagens hoje', q("SELECT status, COUNT(*) AS n FROM mensagens WHERE criado_em > %d GROUP BY status" % (A - 7 * 86400000)))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
