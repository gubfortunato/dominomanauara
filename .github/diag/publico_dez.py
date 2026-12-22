# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
H = "(m.criado_em - 14400000) / 1000"
add('mensagens dos últimos 3 dias', q("SELECT m.id, m.nome, substr(m.texto, 1, 400) AS texto, datetime((m.criado_em - 14400000) / 1000, 'unixepoch') AS em FROM mensagens m WHERE m.criado_em > %d ORDER BY m.criado_em DESC LIMIT 25" % (A - 3 * 86400000)))
add('colunas de mensagens', q("SELECT name FROM pragma_table_info('mensagens')"))
add('linga: aparelhos', q("SELECT substr(j.aparelho, 1, 6) AS ap, datetime((j.em - 14400000) / 1000, 'unixepoch') AS nome_em, (SELECT datetime((primeiro - 14400000) / 1000, 'unixepoch') FROM jogadores g WHERE g.aparelho = j.aparelho) AS primeiro, (SELECT datetime((ultimo - 14400000) / 1000, 'unixepoch') FROM jogadores g WHERE g.aparelho = j.aparelho) AS ultimo, EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = j.aparelho AND p.ate > %d) AS plano, EXISTS (SELECT 1 FROM progresso p WHERE p.aparelho = j.aparelho) AS copia, (SELECT COUNT(DISTINCT dia) FROM pessoa_dia d WHERE d.aparelho = j.aparelho) AS dias, (SELECT COUNT(*) FROM pessoa_dia d WHERE d.aparelho = j.aparelho AND d.dia = '2026-12-21') AS hoje FROM jogadores_nome j WHERE lower(j.nome) LIKE 'linga%%' OR lower(j.nome) LIKE '%%linga' ORDER BY j.em DESC LIMIT 12" % A))
add('mesmo nome e mesma rede no mesmo dia, em aparelhos diferentes (perfil refeito?), por dia', q("SELECT dia, COUNT(*) AS casos FROM (SELECT dia, nome, marca, COUNT(DISTINCT aparelho) AS k FROM pessoa_dia WHERE dia >= '2026-12-08' GROUP BY dia, nome, marca HAVING k > 1) GROUP BY dia ORDER BY dia"))
add('pessoas por dia', q("SELECT dia, COUNT(DISTINCT aparelho) AS ap, COUNT(DISTINCT nome) AS nomes FROM pessoa_dia WHERE dia >= '2026-12-08' GROUP BY dia ORDER BY dia"))
add('vendas de 20 e 21/12', q("SELECT produto, valor, status, datetime((pago_em - 14400000) / 1000, 'unixepoch') AS pago FROM pedidos WHERE pago_em > %d ORDER BY pago_em DESC LIMIT 20" % (A - 2 * 86400000)))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
