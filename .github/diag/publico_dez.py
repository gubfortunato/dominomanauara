# 22/12: conferir as reguas do painel da auditoria das 21h (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request, urllib.error
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
M = "date((%s - 14400000) / 1000, 'unixepoch')"
P = M % 'pago_em'
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
def z(t,sql): add(t, q(sql)); time.sleep(4)

add('nps', q("SELECT criado, nota, classe, versao, socio, gatilho, completo, status, respondido, aparelho IS NOT NULL AS topou, substr(chave, 1, 6) AS ch, q FROM nps ORDER BY criado"))
add('visto', q("SELECT dia, gatilho, socio, n FROM nps_visto ORDER BY dia"))
D1 = "date((primeiro-14400000)/1000,'unixepoch')"
add('novos', q(f"SELECT {D1} AS dia, COUNT(*) AS n, SUM(partidas = 0) AS sem, SUM(partidas BETWEEN 1 AND 3) AS poucas FROM jogadores WHERE primeiro > {A - 40 * 86400000} AND aparelho NOT LIKE 'teste-%' GROUP BY 1 ORDER BY 1"))
add('desist', q("SELECT * FROM desistencias ORDER BY dia DESC LIMIT 40"))
add('denuncias', q(f"SELECT {'date((criado_em-14400000)/1000,' + chr(39) + 'unixepoch' + chr(39) + ')'} AS dia, tipo, COUNT(*) AS n FROM mensagens WHERE criado_em > {A - 30 * 86400000} GROUP BY 1, 2 ORDER BY 1"))
add('bloq', q(f"SELECT date((em-14400000)/1000,'unixepoch') AS dia, COUNT(*) AS n FROM bloqueios WHERE em > {A - 30 * 86400000} GROUP BY 1"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
