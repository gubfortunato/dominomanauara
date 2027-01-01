# 01/01 (dono): o que pesa nas notas, sem nomes. So SELECT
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
z('quest', "SELECT criado, nota, socio, gatilho, q FROM nps WHERE q IS NOT NULL AND (status IS NULL OR status <> 'teste') ORDER BY criado")
z('msgs', f"SELECT criado_em, tipo, versao, status, substr(texto, 1, 400) AS texto FROM mensagens WHERE criado_em > {A} - 8 * 86400000 ORDER BY criado_em")
z('aband', "SELECT dia, COUNT(*) AS gente, SUM(n) AS n FROM abandonos GROUP BY dia ORDER BY dia")
z('parados', "SELECT dia, COUNT(*) AS gente, SUM(partidas) AS partidas, SUM(jogadas) AS jogadas, SUM(trocas) AS trocas FROM parados WHERE dia >= '2026-12-18' GROUP BY dia ORDER BY dia")
z('tempo', "SELECT dia, k, n FROM tempo_uso WHERE dia >= '2026-12-28' ORDER BY dia, k")
z('jogo_hora', "SELECT * FROM jogo_hora WHERE dia >= '2026-12-30' ORDER BY dia, hora")
z('partidas', "SELECT dia, COUNT(*) AS gente, SUM(n) AS n FROM partidas_dia WHERE dia >= '2026-12-18' GROUP BY dia ORDER BY dia")
z('denuncias', f"SELECT strftime('%Y-%m-%d', (em - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM papo_denuncias WHERE em > {A} - 15 * 86400000 GROUP BY dia ORDER BY dia")
z('falhas', "SELECT substr(hora, 1, 10) AS dia, rota, SUM(n) AS n FROM falhas GROUP BY dia, rota ORDER BY dia DESC LIMIT 30")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
