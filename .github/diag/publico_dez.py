# 25/12 (pedido do dono: "entender por que parou de crescer"). Só SELECT. Cada aparelho vira um número sorteado pela ordem da tabela; sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    for k in range(3):
        r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
        try: return json.loads(r.stdout)[0]['results']
        except Exception: e = (r.stderr or r.stdout or '')[-300:]; time.sleep(6)
    return [{'erro': e}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
def z(t, sql): add(t, q(sql)); time.sleep(3)
# rodada 1798235453
D = lambda c: f"CAST((({c}) - 14400000) / 86400000 AS INTEGER)"   # dia de Manaus em número
DT = lambda c: f"CAST(julianday({c}) - 2440587.5 AS INTEGER)"     # 'AAAA-MM-DD' em número
F = "j.aparelho NOT LIKE 'teste-%'"
z('ac60', f"""SELECT {DT('x.dia')} AS d, group_concat(x.r) AS x FROM (SELECT DISTINCT a.dia, j.rowid AS r FROM acessos_hora a JOIN jogadores j ON j.aparelho = a.aparelho WHERE a.dia >= '2026-12-25' AND {F}) x GROUP BY x.dia""")
z('pd60', f"""SELECT {DT('p.dia')} AS d, group_concat(j.rowid || ':' || p.n) AS x FROM partidas_dia p JOIN jogadores j ON j.aparelho = p.aparelho WHERE p.dia >= '2026-12-25' AND {F} GROUP BY p.dia""")
z('cliente_hora', "SELECT dia, hora, COUNT(*) AS n FROM acessos_hora WHERE dia >= '2026-12-25' GROUP BY dia, hora")
z('nm_vazio', "SELECT date((j.primeiro - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n, SUM(x.aparelho IS NULL) AS sem_linha FROM jogadores j LEFT JOIN jogadores_nome x ON x.aparelho = j.aparelho WHERE j.semente = 0 AND j.primeiro >= 1797393600000 GROUP BY dia")
z('burnov', "SELECT date((em - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM bloqueios GROUP BY dia")
add('hora', [int(time.time() / 60)])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
