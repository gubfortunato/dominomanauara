# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
LG = "(SELECT aparelho FROM jogadores_nome WHERE nome = 'Linga')"
add('linga: jogos', q("SELECT partidas, maos, jogou, informou, semente FROM jogadores WHERE aparelho = " + LG))
add('linga: conversa', q("SELECT de, substr(texto, 1, 300) AS texto, datetime((em - 14400000) / 1000, 'unixepoch') AS em FROM suporte WHERE aparelho = (SELECT aparelho FROM mensagens WHERE id = 209) ORDER BY em DESC LIMIT 8"))
add('linga: o aparelho da mensagem é o mesmo?', q("SELECT aparelho = " + LG + " AS mesmo, versao, tipo FROM mensagens WHERE id = 209"))
add('linga: ranking', q("SELECT periodo, ganhas, jogadas, aparelho = " + LG + " AS mesmo FROM ranking WHERE lower(nome) LIKE '%linga%' ORDER BY periodo DESC LIMIT 8"))
add('linga: turma, vistos', q("SELECT (SELECT COUNT(*) FROM turma_membros WHERE lower(nome) LIKE '%linga%') AS turma, (SELECT COUNT(*) FROM jogadores_vistos WHERE lower(nome) LIKE '%linga%') AS vistos"))
add('nível guardado para todos?', q("SELECT COUNT(*) AS copias FROM progresso"))
add('tempo guardado em pessoa_dia', q("SELECT MIN(dia) AS de, MAX(dia) AS ate FROM pessoa_dia"))
add('perfil refeito em 3 dias: mesmo nome e rede, aparelho novo criado depois do antigo', q("SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = b.aparelho OR p.aparelho = a.aparelho)) AS socios FROM (SELECT DISTINCT nome, marca, aparelho FROM pessoa_dia) a JOIN (SELECT DISTINCT nome, marca, aparelho FROM pessoa_dia) b ON b.nome = a.nome AND b.marca = a.marca AND b.aparelho <> a.aparelho JOIN jogadores ja ON ja.aparelho = a.aparelho JOIN jogadores jb ON jb.aparelho = b.aparelho WHERE jb.primeiro > ja.primeiro"))
add('caixa: últimos 30 dias', q("SELECT id, chave, titulo, substr(texto, 1, 230) AS texto, datetime((em - 14400000) / 1000, 'unixepoch') AS em FROM caixa ORDER BY id DESC LIMIT 32"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
