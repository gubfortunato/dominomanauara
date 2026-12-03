# 03/12 (só leitura): por que o "sentimos sua falta" quase não saiu. Só contagens.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== lembretes de volta (só contagens)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
AG = "(strftime('%s','now') * 1000)"
D = 86400000
SUMIU = "MAX(COALESCE(a.ultimo_jogo, a.criado_em), COALESCE((SELECT j.ultimo FROM jogadores j WHERE j.aparelho = a.aparelho), 0))"
def add(t, sql): L.append('== ' + t); L.append(json.dumps(q(sql), ensure_ascii=False))
add('avisos_volta por fase: quantos, primeiro e último envio (dia Manaus)', "SELECT fase, COUNT(*) AS n, date((MIN(em) - 4 * 3600000) / 1000, 'unixepoch') AS primeiro, date((MAX(em) - 4 * 3600000) / 1000, 'unixepoch') AS ultimo FROM avisos_volta GROUP BY fase")
add('inscrições: total, com avisos.aparelho igual a um código de jogadores, com avisos_id, sem ultimo_jogo',
    "SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM jogadores j WHERE j.aparelho = a.aparelho)) AS aparelho_casa, SUM(EXISTS (SELECT 1 FROM avisos_id i WHERE i.endpoint = a.endpoint)) AS com_id, SUM(a.ultimo_jogo IS NULL) AS sem_ultimo_jogo FROM avisos a")
add('pela regra de hoje (base = último jogo avisado): quantos em cada janela',
    f"SELECT SUM({SUMIU} >= {AG} - 2 * {D}) AS ate_2, SUM({SUMIU} < {AG} - 2 * {D} AND {SUMIU} >= {AG} - 7 * {D}) AS de_2_a_7, SUM({SUMIU} < {AG} - 7 * {D} AND {SUMIU} >= {AG} - 30 * {D}) AS de_7_a_30, SUM({SUMIU} < {AG} - 30 * {D} AND {SUMIU} >= {AG} - 90 * {D}) AS de_30_a_90, SUM({SUMIU} < {AG} - 90 * {D}) AS mais_90 FROM avisos a")
add('pelo último dia que abriu o app (jogadores.ultimo pelo avisos_id): quantos em cada janela',
    f"SELECT SUM(u >= {AG} - 2 * {D}) AS ate_2, SUM(u < {AG} - 2 * {D} AND u >= {AG} - 7 * {D}) AS de_2_a_7, SUM(u < {AG} - 7 * {D} AND u >= {AG} - 30 * {D}) AS de_7_a_30, SUM(u < {AG} - 30 * {D}) AS mais_30, SUM(u IS NULL) AS sem_codigo FROM (SELECT (SELECT MAX(j.ultimo) FROM avisos_id i JOIN jogadores j ON j.aparelho = i.aparelho WHERE i.endpoint = a.endpoint) AS u FROM avisos a)")
add('dos sumidos há 7 a 30 dias (pelo app): o último jogo avisado ao servidor e o último envio',
    f"""SELECT SUM(COALESCE(a.ultimo_jogo, a.criado_em) >= {AG} - 7 * {D}) AS jogo_recente, SUM(COALESCE(a.ultimo_jogo, a.criado_em) < {AG} - 7 * {D}) AS jogo_antigo,
      SUM(COALESCE(a.ultimo_envio, 0) >= {AG} - 3 * {D}) AS envio_3_dias, SUM(a.envios) AS envios, COUNT(*) AS n
    FROM avisos a WHERE (SELECT MAX(j.ultimo) FROM avisos_id i JOIN jogadores j ON j.aparelho = i.aparelho WHERE i.endpoint = a.endpoint) BETWEEN {AG} - 30 * {D} AND {AG} - 7 * {D}""")
open(OUT, 'a').write('\n'.join(L) + '\n')
