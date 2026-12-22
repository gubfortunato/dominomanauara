# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
MB = "(SELECT aparelho FROM mensagens WHERE id = 209)"
T = "datetime((%s - 14400000) / 1000, 'unixepoch')"
add('linga: o aparelho da mensagem', q("SELECT " + T % 'primeiro' + " AS primeiro, " + T % 'ultimo' + " AS ultimo, partidas, maos, (SELECT nome FROM jogadores_nome n WHERE n.aparelho = j.aparelho) AS nome, EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = j.aparelho) AS plano FROM jogadores j WHERE aparelho = " + MB))
add('linga: dias e redes dos dois', q("SELECT dia, nome, substr(aparelho, 1, 4) AS ap, substr(marca, 1, 4) AS rede, " + T % 'em' + " AS em FROM pessoa_dia WHERE aparelho = " + MB + " OR lower(nome) LIKE '%linga%' OR aparelho = (SELECT aparelho FROM jogadores_nome WHERE nome = 'Linga') ORDER BY em"))
PAR = "(SELECT DISTINCT a.nome AS nome, a.aparelho AS velho, b.aparelho AS novo, ja.ultimo AS vult, ja.primeiro AS vpri, jb.primeiro AS npri, jb.ultimo AS nult, ja.partidas AS vpart, jb.partidas AS npart FROM pessoa_dia a JOIN pessoa_dia b ON b.nome = a.nome AND b.marca = a.marca AND b.aparelho <> a.aparelho JOIN jogadores ja ON ja.aparelho = a.aparelho JOIN jogadores jb ON jb.aparelho = b.aparelho WHERE jb.primeiro > ja.primeiro)"
add('pares: o velho foi usado de novo depois de o novo nascer?', q("SELECT COUNT(*) AS pares, SUM(vult > npri + 600000) AS os_dois_em_uso, SUM(vult <= npri + 600000) AS velho_abandonado, SUM(npri > %d) AS novo_nasceu_em_3_dias, SUM(npri > %d AND vult <= npri + 600000) AS refeito_agora FROM %s" % (A - 3 * 86400000, A - 3 * 86400000, PAR)))
add('refeitos agora: quanto tempo parado antes', q("SELECT ROUND((npri - vult) / 3600000.0, 1) AS horas_parado, ROUND((vult - vpri) / 86400000.0, 1) AS dias_de_vida, vpart, npart, EXISTS (SELECT 1 FROM planos p WHERE p.aparelho IN (velho, novo)) AS socio FROM %s WHERE npri > %d AND vult <= npri + 600000 ORDER BY npri DESC LIMIT 25" % (PAR, A - 3 * 86400000)))
add('aparelhos por apelido no mês (ranking do mês)', q("SELECT k AS aparelhos, COUNT(*) AS apelidos FROM (SELECT lower(nome) AS n, COUNT(DISTINCT aparelho) AS k FROM ranking WHERE periodo = 'M2026-12' GROUP BY lower(nome)) GROUP BY k ORDER BY k"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
